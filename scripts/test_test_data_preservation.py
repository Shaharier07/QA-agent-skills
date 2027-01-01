#!/usr/bin/env python3
"""Tests for the tools of sqa-test-data-registry (standard library only).

    python3 scripts/test_test_data_preservation.py
"""
import contextlib
import io
import json
import os
import pathlib
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

TOOLS = pathlib.Path(__file__).resolve().parent.parent / ".claude/skills/sqa-test-data-registry/scripts"
sys.path.insert(0, str(TOOLS))
sys.dont_write_bytecode = True
import scan_cleanup  # noqa: E402
import test_data_registry as tdr  # noqa: E402

BASE = ["ENVIRONMENT=staging", "SCENARIO=TC-LOGIN-01", "EXECUTION_ID=shop-20261231-1-T03"]


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name)
        self.file = self.dir / ".env.test-data.local"

    def run_tool(self, *args, stdin="", file=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), mock.patch("sys.stdin", io.StringIO(stdin)):
            code = tdr.main(["--file", str(file or self.file), *args])
        return code, out.getvalue() + err.getvalue()

    def ok(self, *args, **kw):
        code, out = self.run_tool(*args, **kw)
        self.assertEqual(code, 0, out)
        return out

    def refused(self, *args, code=1, **kw):
        got, out = self.run_tool(*args, **kw)
        self.assertEqual(got, code, out)
        return out

    def user(self, n=1, **extra):
        name = f"QA_TEST_USER_{n:03d}"
        self.ok("add", "TEST_USER", f"EMAIL=qa{n}@example.test", *BASE, *[f"{k}={v}" for k, v in extra.items()], "--generate", "PASSWORD")
        self.ok("confirm", name, f"ID=user_{n}", "--read-back", "GET user returned 200")
        return name

    def data(self):
        return tdr.Registry(self.file).load().data

    def value(self, var):
        return re.search(rf"^{var}=(.*)$", self.file.read_text(), re.M).group(1).strip("'")


class Storage(Case):
    def test_nothing_is_added_before_init(self):
        self.assertIn("STOP", self.refused("add", "TEST_USER", *BASE, code=2))
        self.assertFalse(self.file.exists())

    def test_create_save_verify_and_names(self):
        self.ok("init")
        self.assertEqual([self.user(1), self.user(2)], ["QA_TEST_USER_001", "QA_TEST_USER_002"])
        self.assertIn("QA_TEST_USER_001_ID=user_1", self.file.read_text())
        self.assertIn("OK · 2 entities", self.ok("verify"))

    def test_verify_reports_an_entity_that_was_never_read_back(self):
        self.ok("init")
        self.ok("add", "ORDER", *BASE)
        self.assertIn("no ID", self.refused("verify"))
        self.ok("set", "QA_ORDER_001", "NOT_CREATED=rejected with 422")
        self.ok("verify")

    def test_other_lines_of_a_convention_file_stay(self):
        shared = self.dir / ".env.local"
        shared.write_text("# app\nAPI_URL=https://x.test   # keep\nexport FOO='a b'\n")
        self.ok("init", file=shared)
        self.ok("add", "ORDER", *BASE, file=shared)
        self.assertTrue(shared.read_text().startswith("# app\nAPI_URL=https://x.test   # keep\nexport FOO='a b'\n"))

    def test_project_env_is_refused(self):
        (self.dir / ".env").write_text("KEEP=1\n")
        self.refused("init", code=2, file=self.dir / ".env")
        self.assertEqual((self.dir / ".env").read_text(), "KEEP=1\n")

    def test_values_survive_quoting_and_the_shell_reads_the_same(self):
        self.ok("init")
        values = ["plain", "with space", "hash # inside", "it's", 'say "hi"', "a$b`c`\\d", "ünï ✓", "it's $5 \"x\" \\ `y`", "", "a=b"]
        for i, v in enumerate(values, 1):
            self.ok("add", "ORDER", f"NOTE={v}", *BASE)
        d = self.data()
        self.assertEqual([d[f"QA_ORDER_{i:03d}"]["NOTE"] for i in range(1, len(values) + 1)], values)
        script = f'set -a; . "{self.file}"; set +a; exec "{sys.executable}" -c "import os,json;print(json.dumps([os.environ[f\'QA_ORDER_{{i:03d}}_NOTE\'] for i in range(1,{len(values) + 1})]))"'
        self.assertEqual(json.loads(subprocess.run(["sh", "-c", script], capture_output=True, text=True, check=True).stdout), values)

    def test_line_break_is_refused(self):
        self.ok("init")
        self.refused("add", "ORDER", "NOTE=a\nQA_ORDER_009_STATUS=APPROVED_FOR_DELETION", *BASE, code=2)
        self.assertEqual(self.data(), {})

    def test_changed_value_needs_a_reason_and_keeps_the_old_one(self):
        self.ok("init")
        n = self.user()
        self.refused("set", n, "EMAIL=new@example.test")
        self.ok("set", n, "EMAIL=new@example.test", "--reason", "changed by TC-PROFILE-02")
        self.assertEqual((self.data()[n]["EMAIL"], self.data()[n]["EMAIL_PREV_1"]), ("new@example.test", "qa1@example.test"))
        old = self.value(f"{n}_PASSWORD")
        self.ok("set", n, "--generate", "PASSWORD", "--reason", "password reset test")
        self.assertEqual(self.value(f"{n}_PASSWORD_PREV_1"), old)
        self.assertNotEqual(self.value(f"{n}_PASSWORD"), old)

    def test_duplicates_are_refused(self):
        self.ok("init")
        self.user()
        self.assertIn("QA_TEST_USER_001", self.refused("add", "TEST_USER", "EMAIL=qa1@example.test", *BASE))
        self.ok("add", "TEST_USER", *BASE)
        self.refused("confirm", "QA_TEST_USER_002", "ID=user_1", "--read-back", "seen")

    def test_status_cannot_be_set_by_hand(self):
        self.ok("init")
        n = self.user()
        self.refused("set", n, "STATUS=APPROVED_FOR_DELETION", "--reason", "x")
        self.refused("add", "ORDER", "STATUS=DELETED_WITH_AUDIT", *BASE)

    @unittest.skipIf(os.name != "posix" or os.geteuid() == 0, "needs POSIX permissions")
    def test_read_only_folder_stops_creation(self):
        self.ok("init")
        self.user()
        before = self.file.read_text()
        os.chmod(self.dir, 0o500)
        self.addCleanup(os.chmod, self.dir, 0o700)
        self.assertIn("STOP", self.refused("add", "ORDER", *BASE, code=2))
        self.assertEqual(self.file.read_text(), before)

    @unittest.skipIf(os.name != "posix", "POSIX permissions")
    def test_only_the_owner_can_read(self):
        self.ok("init")
        self.user()
        self.assertEqual(stat.S_IMODE(self.file.stat().st_mode), 0o600)
        os.chmod(self.file, 0o644)
        self.assertIn("chmod 600", self.refused("verify"))

    def test_parallel_writers_lose_nothing(self):
        self.ok("init")
        cmd = [sys.executable, str(TOOLS / "test_data_registry.py"), "--file", str(self.file), "add", "ORDER", *BASE]
        running = [subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for _ in range(12)]
        self.assertEqual([p.communicate() and p.returncode for p in running], [0] * 12)
        self.assertEqual(sorted(self.data()), [f"QA_ORDER_{i:03d}" for i in range(1, 13)])
        self.assertEqual([p.name for p in self.dir.glob("*.tmp-*")], [])

    def test_removed_entry_is_noticed(self):
        self.ok("init")
        self.user()
        self.file.write_text("# emptied\n")
        os.chmod(self.file, 0o600)
        self.assertIn("no longer in the registry", self.refused("verify"))


class Git(Case):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.dir)], check=True)

    def test_ignored_by_git(self):
        (self.dir / ".gitignore").write_text("node_modules/")
        self.ok("init")
        self.assertEqual((self.dir / ".gitignore").read_text(), "node_modules/\n.env.test-data.local*\n")
        self.ok("init")
        self.user()
        self.assertEqual((self.dir / ".gitignore").read_text().count("test-data"), 1)
        status = subprocess.run(["git", "-C", str(self.dir), "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout
        self.assertNotIn(".env.test-data", status)

    def test_tracked_file_is_refused(self):
        self.file.write_text("X=1\n")
        subprocess.run(["git", "-C", str(self.dir), "add", "-f", self.file.name], check=True)
        self.assertIn("tracked by git", self.refused("init", code=2))


class Credentials(Case):
    def setUp(self):
        super().setUp()
        self.ok("init")
        self.name = self.user()
        self.password = self.value(f"{self.name}_PASSWORD")

    def test_not_on_the_command_line(self):
        out = self.refused("add", "TEST_USER", "PASSWORD=hunter2-hunter2", *BASE)
        self.assertNotIn("hunter2", out)
        self.ok("add", "TEST_USER", *BASE, "--secret", "ACCESS_TOKEN", stdin="tok-123456789\n")
        self.assertEqual(self.data()["QA_TEST_USER_002"]["ACCESS_TOKEN"], "tok-123456789")

    def test_never_in_any_output_or_the_audit_log(self):
        self.ok("fail", self.name, "--reason", "login rejected", "--defect", "BUG-1024")
        for args in (("list",), ("list", "--json"), ("summary", self.name), ("summary", "--defect", "BUG-1024"), ("verify",)):
            self.assertNotIn(self.password, self.ok(*args))
        self.assertIn(f"${self.name}_PASSWORD", self.ok("summary", self.name))
        self.assertNotIn(self.password, (self.dir / "artifacts/test-data/audit-log.jsonl").read_text())
        self.assertNotIn(self.password, self.refused("get", self.name, "PASSWORD"))
        self.assertEqual(self.ok("get", self.name, "PASSWORD", "--reveal").strip(), self.password)

    def test_free_text_with_a_credential_is_refused(self):
        out = self.refused("fail", self.name, "--reason", f"login with {self.password} failed")
        self.assertNotIn(self.password, out)

    def test_leaks(self):
        reports = self.dir / "reports"
        reports.mkdir()
        (reports / "ok.md").write_text(f"Login with ${self.name}_PASSWORD fails\n")
        self.ok("leaks", str(reports))
        (reports / "bad.md").write_text(f"line\nLogin with {self.password} fails\n")
        out = self.refused("leaks", str(reports))
        self.assertIn("bad.md:2", out)
        self.assertIn("skipped", self.ok("leaks", str(reports / "ok.md"), str(self.dir / "SQA-Evidence")))
        self.refused("leaks", str(self.dir / "SQA-Evidence"), code=2)
        self.assertNotIn(self.password, out)


class Lifecycle(Case):
    def setUp(self):
        super().setUp()
        self.ok("init")
        self.u = self.user()
        self.ok("add", "ORDER", f"RELATED_IDS={self.u}", *BASE)
        self.o = "QA_ORDER_001"
        self.ok("confirm", self.o, "ID=ord_1", "--read-back", "order page shows it")

    def st(self, name):
        return self.data()[name]["STATUS"]

    def approve(self, *names, **kw):
        self.ok("request-delete", *names, "--reason", "asked by the owner", "--shared", "no")
        return self.ok("approve", *names, "--approved-by", "Dana Lee", "--statement", "Yes, delete them")

    def test_pass_keeps_the_data(self):
        self.ok("pass", self.u, "--scenario", "TC-9")
        self.assertEqual((self.st(self.u), self.data()[self.u]["USED_IN"]), ("ACTIVE", "TC-9"))

    def test_fail_preserves_the_record_and_what_belongs_to_it(self):
        other = self.user(2)
        self.ok("fail", self.o, "--reason", "total is wrong")
        self.assertEqual([self.st(n) for n in (self.o, self.u, other)], ["PRESERVED_FOR_REPRODUCTION"] * 2 + ["ACTIVE"])
        self.ok("link", self.o, "--defect", "BUG-7")
        self.assertEqual([self.data()[n]["DEFECT_ID"] for n in (self.o, self.u)], ["BUG-7"] * 2)
        audit = [json.loads(x) for x in (self.dir / "artifacts/test-data/audit-log.jsonl").read_text().splitlines()]
        self.assertEqual([x["to"] for x in audit if x["entity"] == self.o and "from" in x][-2:], ["FAILED_TEST_DATA", "PRESERVED_FOR_REPRODUCTION"])

    def test_preserved_data_is_not_handed_out_for_changes(self):
        self.ok("fail", self.u, "--reason", "x")
        self.refused("reserve", self.u, "--for", "sqa-tester")
        self.ok("reserve", self.u, "--for", "sqa-retester", "--read-only")
        self.assertIn("no matching", self.ok("list", "--type", "TEST_USER", "--reusable"))

    def test_deletion_needs_every_step(self):
        self.assertIn("not approved", self.refused("check-delete", self.o))
        self.refused("deleted", self.o, "--evidence", "404")
        self.refused("approve", self.o, "--approved-by", "Dana Lee", "--statement", "yes")
        self.ok("request-delete", self.o, "--reason", "asked", "--shared", "no")
        self.refused("check-delete", self.o)
        for robot in ("sqa-lead", "sqa-test-data-manager", "SQA-Manager", "qa-lead", "Claude", "sqa-automation-engineer", "CI"):
            self.refused("approve", self.o, "--approved-by", robot, "--statement", "approved")
        self.ok("approve", self.o, "--approved-by", "Dana Lee", "--statement", "Yes, delete order 1")
        self.ok("check-delete", self.o)
        self.ok("deleted", self.o, "--evidence", "GET returned 404")
        self.assertEqual((self.st(self.o), self.data()[self.o]["ID"]), ("DELETED_WITH_AUDIT", "ord_1"))
        self.ok("verify")

    def test_open_defect_use_and_dependency_block_deletion(self):
        self.assertIn(self.o, self.refused("request-delete", self.u, "--reason", "x", "--shared", "no"))
        self.ok("reserve", self.o, "--for", "sqa-tester")
        self.assertIn("in use", self.refused("request-delete", self.o, "--reason", "x", "--shared", "no"))
        self.ok("free", self.o, "--for", "sqa-tester")
        self.ok("fail", self.o, "--reason", "wrong", "--defect", "BUG-7")
        self.assertIn("BUG-7", self.refused("request-delete", self.o, "--reason", "x", "--shared", "no"))
        self.ok("release", self.o, "--defect", "BUG-7", "--reason", "Fixed, retested")
        self.assertEqual((self.st(self.o), self.st(self.u)), ("ACTIVE", "PRESERVED_FOR_REPRODUCTION"))
        self.approve(self.o)

    def test_a_failure_after_approval_wins(self):
        self.approve(self.o)
        self.ok("fail", self.o, "--reason", "new failure", "--defect", "BUG-8")
        self.refused("check-delete", self.o)

    def test_release_keeps_data_while_another_defect_is_open(self):
        self.ok("fail", self.o, "--reason", "wrong", "--defect", "BUG-7")
        self.ok("link", self.o, "--defect", "BUG-8")
        self.assertIn("BUG-8", self.ok("release", self.o, "--defect", "BUG-7", "--reason", "Fixed"))
        self.assertEqual(self.st(self.o), "PRESERVED_FOR_REPRODUCTION")

    def test_reopened_defect_protects_again(self):
        self.ok("fail", self.o, "--reason", "wrong", "--defect", "BUG-7")
        self.ok("release", self.o, "--defect", "BUG-7", "--reason", "Fixed")
        self.ok("link", self.o, "--defect", "BUG-7")
        self.assertEqual(self.st(self.o), "PRESERVED_FOR_REPRODUCTION")

    def test_edited_status_without_approval_is_noticed(self):
        self.file.write_text(self.file.read_text().replace("QA_ORDER_001_STATUS=ACTIVE", "QA_ORDER_001_STATUS=DELETED_WITH_AUDIT"))
        self.assertIn("without an approval", self.refused("verify"))


# ---------------------------------------------------------------- cleanup scanner
BAD = {  # file name -> (code, number of BLOCK findings)
    "playwright.spec.ts": ("test.afterEach(async ({ request, page }) => {\n  await page.close();\n  await request.delete(`/api/users/${id}`);\n});\n", 1),
    "fixture.ts": ("export const test = base.extend({\n  user: async ({ api }, use) => {\n    const u = await api.post('/users');\n    await use(u);\n    await api.delete('/users/' + u.id);\n  },\n});\n", 1),
    "one_line.spec.js": ("afterAll(() => deleteUser(id));\n", 1),
    "cypress.cy.js": ("after(() => {\n  cy.clearCookies();\n  cy.request('DELETE', `/api/orders/${id}`);\n});\n", 1),
    "SeleniumTest.java": ("class T {\n  @AfterMethod\n  public void end() {\n    driver.quit();\n    given().when().delete(\"/users/\" + id);\n  }\n}\n", 1),
    "nunit.cs": ("[TearDown]\npublic async Task End() {\n  driver.Quit();\n  await client.DeleteAsync(\"/users/1\");\n}\n", 1),
    "load.k6.js": ("export function teardown(data) {\n  http.del(`${BASE}/users/${data.id}`);\n}\n", 1),
    "conftest.py": ("import pytest\n@pytest.fixture\ndef user(api):\n    u = api.post('/users').json()\n    yield u\n    api.delete(f\"/users/{u['id']}\")\n\ndef test_x(user):\n    pass\n", 1),
    "unit.py": ("class T:\n    def tearDown(self):\n        self.db.execute('DELETE FROM users WHERE id=1')\n", 1),
    "ui.spec.ts": ("test.afterEach(async ({ page }) => {\n  await page.getByRole('button', { name: 'Delete' }).click();\n});\n", 1),
    "command.cy.ts": ("afterEach(() => {\n  cy.deleteUser(id)\n})\n", 1),
    "Repo.java": ("class A {\n  @AfterEach\n  void tidy() {\n    userRepository.deleteAll();\n  }\n}\n", 1),
    "test_finalizer.py": ("def test_a(request, api):\n    request.addfinalizer(lambda: api.delete('/u/1'))\n", 1),
    "gql.test.ts": ("afterAll(async () => {\n  await gql(`mutation { deleteCustomer(id: 1) { id } }`);\n});\n", 1),
    "reset.sql": ("-- fixture\nTRUNCATE TABLE orders;\nDROP TABLE users;\n", 2),
    "ci.yml": ("jobs:\n  e2e:\n    steps:\n      - run: npx playwright test\n      - name: tidy\n        if: always()\n        run: curl -X DELETE $API/users/$ID\n", 1),
    "gitlab.yml": ("e2e:\n  script:\n    - npx cypress run\n  after_script:\n    - docker compose down -v\n", 1),
}
HARMLESS = {
    "close.spec.ts": "test.afterEach(async ({ page, context }) => {\n  await context.clearCookies();\n  await page.evaluate(() => localStorage.clear());\n  await context.close();\n  // await request.delete('/api/users/1');\n  cache.delete(key);\n});\n",
    "Close.java": "class T {\n  @After\n  public void end() {\n    driver.manage().deleteAllCookies();\n    driver.quit();\n  }\n}\n",
    "conftest.py": "import pytest\n@pytest.fixture\ndef page(browser):\n    p = browser.new_page()\n    yield p\n    p.close()\n    remove_temp_files()\n",
    "ci.yml": "jobs:\n  e2e:\n    steps:\n      - if: always()\n        uses: actions/upload-artifact@v4\n",
}


class Scanner(Case):
    def scan(self, name, text):
        f = self.dir / name
        f.write_text(text)
        return [x[0] for x in scan_cleanup.scan_file(f)]

    def test_destructive_cleanup_is_blocked(self):
        for name, (code, count) in BAD.items():
            with self.subTest(name):
                self.assertEqual(self.scan(name, code), ["BLOCK"] * count)

    def test_harmless_cleanup_is_left_alone(self):
        for name, code in HARMLESS.items():
            with self.subTest(name):
                self.assertEqual(self.scan(name, code), [])

    def test_delete_as_the_feature_under_test_is_for_review(self):
        self.assertEqual(self.scan("delete.spec.ts", "test('TC-7 deletes a user', async ({ request }) => {\n  const r = await request.delete('/api/users/1');\n});\n"), ["REVIEW"])

    def test_unclear_helper_is_for_review(self):
        self.assertEqual(self.scan("rtl.test.tsx", "afterEach(() => {\n  cleanup();\n  jest.clearAllMocks();\n  vi.resetModules();\n});\n"), ["REVIEW"])

    def test_postman_collection(self):
        req = {"name": "Delete user", "request": {"method": "DELETE", "url": "{{base}}/users/1"}}
        self.assertEqual(self.scan("a.postman_collection.json", json.dumps({"item": [{"name": "Cleanup", "item": [req]}, {"name": "Users", "item": [req]}]})),
                         ["BLOCK", "REVIEW"])

    def test_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            (self.dir / "a.spec.ts").write_text(HARMLESS["close.spec.ts"])
            self.assertEqual(scan_cleanup.main([str(self.dir)]), 0)
            (self.dir / "b.spec.ts").write_text(BAD["one_line.spec.js"][0])
            self.assertEqual(scan_cleanup.main([str(self.dir)]), 1)
            self.assertEqual(scan_cleanup.main([str(self.dir / "missing")]), 2)


if __name__ == "__main__":
    unittest.main()
