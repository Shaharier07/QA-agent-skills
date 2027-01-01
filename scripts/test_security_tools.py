#!/usr/bin/env python3
"""Tests for the four offline security tools (standard library only). No request is sent to any host.

    python3 scripts/test_security_tools.py
"""
import base64
import contextlib
import datetime
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SKILLS = pathlib.Path(__file__).resolve().parent.parent / ".claude/skills"
for s in ("sqa-threat-model", "sqa-risk-score", "sqa-secret-scan", "sqa-security-config-test"):
    sys.path.insert(0, str(SKILLS / s / "scripts"))
sys.dont_write_bytecode = True
import check_http_security as http  # noqa: E402
import cvss31  # noqa: E402
import scan_secrets  # noqa: E402
import security_scope as gate  # noqa: E402

TODAY = datetime.date.today()
DAY = lambda n: (TODAY + datetime.timedelta(days=n)).isoformat()


def call(main, *args, stdin="", env=None):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch("sys.stdin", io.StringIO(stdin)), \
            mock.patch.dict(os.environ, env or {}):
        try:
            code = main(list(args))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue()


class Temp(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)


class ScopeGate(Temp):
    def scope(self, target=None, **top):
        t = {"host": "staging.example.test", "environment": "staging", "categories": ["passive", "access-control", "authentication"]}
        t.update(target or {})
        data = {"authorised_by": "user", "authorised_on": DAY(-1), "valid_until": DAY(5), "quote": "test staging", "targets": [t], "never": []}
        data.update(top)
        f = self.dir / "security-scope.json"
        f.write_text(json.dumps(data))
        return str(f)

    def check(self, url, category="passive", *extra, file=None, **kw):
        return call(gate.main, "check", "--file", file or self.scope(**kw), "--url", url, "--category", category, *extra)

    def allowed(self, *a, **kw):
        code, out = self.check(*a, **kw)
        self.assertEqual(code, 0, out)

    def denied(self, *a, code=1, **kw):
        got, out = self.check(*a, **kw)
        self.assertEqual(got, code, out)
        self.assertIn("DENIED", out)
        return out

    def test_allows_only_what_is_listed(self):
        self.allowed("https://staging.example.test/login")
        self.allowed("https://STAGING.example.test:443/login", "access-control")
        self.denied("https://staging.example.test/login", "input-probe")
        self.denied("https://www.example.test/")
        self.denied("https://staging.example.test:8443/")
        self.denied("https://staging.example.test.evil.test/")

    def test_no_or_broken_scope_file_denies(self):
        self.denied("https://staging.example.test/", file=str(self.dir / "none.json"), code=2)
        bad = self.dir / "bad.json"
        bad.write_text("{")
        self.denied("https://staging.example.test/", file=str(bad), code=2)

    def test_init_authorises_nothing_and_never_overwrites(self):
        f = str(self.dir / "new" / "scope.json")
        self.assertEqual(call(gate.main, "init", "--file", f)[0], 0)
        self.denied("https://staging.example.test/", file=f, code=2)
        mine = self.scope()
        before = pathlib.Path(mine).read_text()
        call(gate.main, "init", "--file", mine)
        self.assertEqual(pathlib.Path(mine).read_text(), before)

    def test_only_a_person_can_authorise(self):
        for robot in ("sqa-lead", "sqa-coordinator", "qa-manager", "Claude", "CI"):
            self.denied("https://staging.example.test/", file=self.scope(authorised_by=robot), code=2)
        for person in ("user", "Dana Lee", "the product owner"):
            self.allowed("https://staging.example.test/", file=self.scope(authorised_by=person))

    def test_dates(self):
        self.denied("https://staging.example.test/", authorised_on=DAY(-9), valid_until=DAY(-1))
        self.denied("https://staging.example.test/", authorised_on=DAY(1), valid_until=DAY(3))
        self.allowed("https://staging.example.test/", authorised_on=DAY(0), valid_until=DAY(0))
        self.denied("https://staging.example.test/", valid_until="", code=2)

    def test_tricky_urls(self):
        for url in ("https://staging.example.test@evil.test/", "https://evil.test/?u=https://staging.example.test/",
                    "https://evil.test\\@staging.example.test/", "ftp://staging.example.test/", "staging.example.test/login",
                    "https://staging.example.test:bad/", "https://user:x@staging.example.test/", ""):
            if url:
                self.denied(url)
        self.assertEqual(self.check("")[0], 2)

    def test_paths(self):
        t = {"paths": ["/app"], "excluded_paths": ["/app/billing"]}
        self.allowed("https://staging.example.test/app/users", target=t)
        for path in ("/", "/application", "/app/billing/1", "/app/../admin", "/app/%2e%2e/admin", "/app/x/%252e%252e/billing", "/app//billing",
                     "/app/./billing"):
            self.denied("https://staging.example.test" + path, target=t)
        self.denied("https://staging.example.test/", target={"paths": []}, code=2)

    def test_exclusion_wins_over_another_target(self):
        base = {"host": "staging.example.test", "environment": "staging", "categories": ["passive"]}
        f = self.scope(targets=[base, dict(base, excluded_paths=["/billing"])])
        self.denied("https://staging.example.test/billing", file=f)

    def test_never_list_wins(self):
        self.denied("https://staging.example.test/", never=["staging.example.test"])

    def test_forbidden_restricted_and_production(self):
        self.denied("https://staging.example.test/", "denial-of-service")
        for c in gate.FORBIDDEN:
            self.denied("https://staging.example.test/", target={"categories": ["passive", c]}, code=2)
        self.denied("https://staging.example.test/", target={"categories": ["fuzzing"]}, code=2)
        self.allowed("https://staging.example.test/", "fuzzing", target={"categories": ["fuzzing"], "restricted_authorisation": "yes, 2 per second"})
        self.denied("https://staging.example.test/", target={"environment": "production"}, code=2)
        self.allowed("https://staging.example.test/", target={"environment": "production", "production_authorisation": "yes, production"})

    def test_no_wildcards_or_ranges(self):
        for host in ("*.example.test", "*", "10.0.0.0/8", "https://staging.example.test", "", "a b"):
            self.denied("https://staging.example.test/", target={"host": host}, code=2)

    def test_named_port(self):
        self.allowed("http://localhost:3000/", target={"host": "localhost:3000", "environment": "local"})
        self.denied("http://localhost/", target={"host": "localhost:3000", "environment": "local"})

    def test_attempts(self):
        t = {"max_login_attempts": 3}
        self.allowed("https://staging.example.test/login", "authentication", "--attempts", "3", target=t)
        self.denied("https://staging.example.test/login", "authentication", "--attempts", "4", target=t)
        self.denied("https://staging.example.test/login", "authentication", "--attempts", "1")

    def test_log_has_decisions_but_no_path_or_query(self):
        f = self.scope()
        self.check("https://staging.example.test/reset/abc123?token=zzz", file=f)
        self.check("https://evil.test/", file=f)
        text = pathlib.Path(f + ".log").read_text()
        self.assertEqual([json.loads(l)["decision"] for l in text.splitlines()], ["allowed", "denied"])
        self.assertNotIn("abc123", text)
        self.assertNotIn("zzz", text)


# Vectors and scores published by FIRST in "CVSS v3.1 Examples" (first.org/cvss/v3-1/examples).
FIRST = """6.4 AV:N/AC:L/PR:L/UI:N/S:C/C:L/I:L/A:N
3.1 AV:N/AC:H/PR:N/UI:R/S:U/C:L/I:N/A:N
9.9 AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H
4.2 AV:L/AC:L/PR:H/UI:N/S:U/C:L/I:L/A:L
7.2 AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:H
7.8 AV:L/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H
7.5 AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N
9.8 AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
6.8 AV:N/AC:H/PR:N/UI:N/S:C/C:N/I:H/A:N
6.8 AV:P/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
5.8 AV:N/AC:L/PR:N/UI:N/S:C/C:L/I:N/A:N
5.8 AV:N/AC:L/PR:N/UI:N/S:C/C:N/I:L/A:N
9.3 AV:A/AC:L/PR:N/UI:N/S:C/C:H/I:N/A:H
9.0 AV:N/AC:L/PR:L/UI:R/S:C/C:H/I:H/A:H
8.8 AV:A/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
4.6 AV:P/AC:L/PR:N/UI:N/S:U/C:N/I:H/A:N
8.8 AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H
7.4 AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N
9.6 AV:N/AC:L/PR:N/UI:R/S:C/C:H/I:H/A:H
6.8 AV:N/AC:H/PR:N/UI:R/S:U/C:H/I:H/A:N
6.1 AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N
8.6 AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:L
8.2 AV:L/AC:L/PR:H/UI:N/S:C/C:H/I:H/A:H
6.0 AV:L/AC:L/PR:H/UI:N/S:U/C:N/I:H/A:H
7.6 AV:P/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H"""


class Cvss(unittest.TestCase):
    def test_published_examples(self):
        for line in FIRST.splitlines():
            score, vector = line.split()
            with self.subTest(vector):
                self.assertEqual(cvss31.base_score("CVSS:3.1/" + vector), float(score))

    def test_no_impact_is_zero(self):
        self.assertEqual(cvss31.base_score("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:N/I:N/A:N"), 0.0)

    def test_roundup_of_the_specification(self):
        self.assertEqual((cvss31.roundup(4.02), cvss31.roundup(4.00), cvss31.roundup(0.1 + 0.2)), (4.1, 4.0, 0.3))

    def test_severity_bands(self):
        self.assertEqual([cvss31.severity(s) for s in (0, 0.1, 3.9, 4.0, 6.9, 7.0, 8.9, 9.0, 10)],
                         ["None", "Low", "Low", "Medium", "Medium", "High", "High", "Critical", "Critical"])

    def test_refuses_other_vectors(self):
        good = "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
        for v in ("", good[9:], good.replace("3.1", "4.0"), good + "/E:P", good + "/AV:N", good[:-4], good.replace("AV:N", "AV:X")):
            self.assertEqual(call(cvss31.main, "score", v)[0], 2, v)

    def test_table_leaves_the_reason_open(self):
        code, out = call(cvss31.main, "table", "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("6.5 Medium"))
        self.assertEqual(out.count("| |\n"), 8)


# Built from parts, so that this file holds no string that looks like a real secret.
RANDOM = "q7Zk2Vw9" + "Xb4Rt8Lm" + "3Np6Hs1D"
FAKE = {
    "AWS access key ID": "AKIA" + "Q7ZK2VW9XB4RT8LM",
    "GitHub token": "ghp_" + RANDOM + "Yc5Jf0GaTe2U",
    "Stripe live key": "sk" + "_live_" + RANDOM,
    "Google API key": "AIza" + RANDOM + "Yc5Jf0GaTe2",
    "JSON Web Token": "eyJ" + "hbGciOiJub25lIn0" + "." + "eyJ" + "zdWIiOiIxMjM0In0" + "." + RANDOM,
    "private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
}


class Secrets(Temp):
    def scan(self, *args):
        return call(scan_secrets.main, *(args or (str(self.dir),)))

    def test_every_type_is_found_and_never_printed(self):
        for i, (kind, value) in enumerate(FAKE.items()):
            (self.dir / f"f{i}.js").write_text(f"// line one\nconst x = '{value}'\n")
        (self.dir / "db.py").write_text("URL = 'postgres://app:" + RANDOM + "@db.example.test/app'\n")
        (self.dir / "c.php").write_text("'api_key' => '" + RANDOM + "',\n")
        code, out = self.scan()
        self.assertEqual(code, 1)
        for kind in list(FAKE) + ["password in a connection URL", "hard-coded credential in api_key"]:
            self.assertIn(kind, out)
        self.assertIn("f0.js:2: AWS", out)
        for value in list(FAKE.values())[:-1] + [RANDOM]:
            self.assertNotIn(value, out)
            self.assertNotIn(value[8:20], out)

    def test_context_shows_the_surroundings_without_any_value(self):
        body, words = ["MIIEow" + RANDOM, RANDOM[::-1] + "ab12"], "correct" + "horsebattery"
        (self.dir / "a.js").write_text("// production account\nconst region = 'eu-west-1'\nconst id = '" + FAKE["AWS access key ID"] + "'\n"
                                       "const secretKey = '" + RANDOM + "'\nconst password = '" + words + "'\nstart(region)\n")
        (self.dir / "k.txt").write_text("-----BEGIN " + "PRIVATE KEY-----\n" + "\n".join(body) + "\n-----END " + "PRIVATE KEY-----\nafter the key\n")
        code, out = self.scan("--context", "4", str(self.dir))
        self.assertEqual(code, 1)
        for value in [FAKE["AWS access key ID"], RANDOM, words, *body]:
            self.assertNotIn(value, out)
        for kept in ("// production account", "const region = 'eu-west-1'", "start(region)", "after the key"):
            self.assertIn(kept, out)

    def test_placeholders_and_references_are_not_findings(self):
        (self.dir / "ok.env").write_text("DB_PASSWORD=changeme\nAPI_KEY=${API_KEY}\nAPP_SECRET=<your secret>\nPASSWORD=\n")
        (self.dir / "ok.js").write_text("const password = process.env.DB_PASSWORD\nlabel: { password: 'auth.login.password' }\n"
                                        "const passwordLabel = 'Enter your password'\napiKey: 'YOUR_API_KEY_HERE'\n")
        code, out = self.scan()
        self.assertEqual((code, out.strip()), (0, "0 finding(s) in 2 file(s); 0 not scanned"))

    def test_env_style_lines_count_only_in_configuration_files(self):
        line = "DB_PASSWORD=" + RANDOM + "\n"
        (self.dir / ".env.production").write_text(line)
        (self.dir / "notes.md").write_text(line)
        code, out = self.scan()
        self.assertEqual(code, 1)
        self.assertIn(".env.production:1: hard-coded credential in DB_PASSWORD (24 characters)", out)
        self.assertNotIn("notes.md", out)

    def test_git_ignored_file_is_skipped_and_history_is_read(self):
        git = lambda *a: subprocess.run(["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@example.test", *a],
                                        check=True, capture_output=True)
        git("init", "-q")
        (self.dir / ".gitignore").write_text(".env\n")
        (self.dir / ".env").write_text("DB_PASSWORD=" + RANDOM + "\n")
        (self.dir / "a.js").write_text("const k = '" + FAKE["GitHub token"] + "'\n")
        git("add", "-A")
        git("commit", "-qm", "one")
        (self.dir / "a.js").write_text("const k = process.env.K\n")
        git("commit", "-qam", "two")
        code, out = self.scan()
        self.assertEqual(code, 0, out)
        self.assertIn("files that Git ignores", out)
        code, out = self.scan("--history", "10", str(self.dir))
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"history [0-9a-f]+ a\.js: GitHub token")
        self.assertNotIn(RANDOM, out)
        (self.dir / "a.js").unlink()
        code, out = self.scan()
        self.assertIn("1 tracked file(s)", out)
        self.assertIn("0 not scanned", out)

    def test_what_was_not_scanned_is_listed(self):
        (self.dir / "img.bin").write_bytes(b"\0\1\2")
        (self.dir / "node_modules").mkdir()
        code, out = self.scan()
        self.assertEqual(code, 0)
        self.assertIn("img.bin (binary)", out)
        self.assertIn("node_modules", out)
        self.assertIn("1 not scanned", out)
        self.assertEqual(self.scan(str(self.dir / "missing"))[0], 2)
        self.assertEqual(self.scan("--history", "3", str(self.dir))[0], 2)


SAFE = """HTTP/2 200
content-type: text/html; charset=utf-8
strict-transport-security: max-age=31536000; includeSubDomains
content-security-policy: default-src 'self'; script-src 'self' 'nonce-abc'; frame-ancestors 'none'
x-content-type-options: nosniff
referrer-policy: strict-origin-when-cross-origin
cache-control: no-store
set-cookie: __Host-sid=VALUE123; Path=/; Secure; HttpOnly; SameSite=Lax
"""


def token(head, claims, signature="c2ln"):
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
    return f"{enc(head)}.{enc(claims)}.{signature}"


class Http(Temp):
    def headers(self, text, *args, url="https://staging.example.test/"):
        f = self.dir / "h.txt"
        f.write_text(text)
        return call(http.main, "headers", str(f), "--url", url, *args)

    def test_a_hardened_page_is_clean(self):
        code, out = self.headers(SAFE, "--sensitive", "--session-cookie", "__Host-sid")
        self.assertEqual(code, 0, out)

    def test_a_bare_page(self):
        code, out = self.headers("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nServer: nginx/1.18.0\r\nSet-Cookie: sid=VALUE123; Path=/\r\n\r\n",
                                 "--sensitive", "--session-cookie", "sid")
        self.assertEqual(code, 1)
        for need in ("Strict-Transport-Security is missing", "Content-Security-Policy is missing", "can be framed", "nosniff is missing",
                     "may be cached", "server reveals a version", "Potential Vulnerability: cookie sid has no Secure flag",
                     "Potential Vulnerability: cookie sid has no HttpOnly flag", "no SameSite"):
            self.assertIn(need, out)
        self.assertNotIn("VALUE123", out)
        self.assertNotIn("Confirmed", out)

    def test_weak_csp_and_short_hsts(self):
        out = self.headers(SAFE.replace("'self' 'nonce-abc'", "* 'unsafe-inline' 'unsafe-eval'").replace("31536000", "300"))[1]
        for need in ("inline scripts", "unsafe-eval", "any host", "less than 180 days"):
            self.assertIn(need, out)
        self.assertNotIn("inline scripts", self.headers(SAFE.replace("'nonce-abc'", "'nonce-abc' 'unsafe-inline'"))[1])

    def test_cors(self):
        add = lambda origin, creds="true": SAFE + f"access-control-allow-origin: {origin}\naccess-control-allow-credentials: {creds}\n"
        evil = "https://untrusted.example.test"
        self.assertIn("Potential Vulnerability: CORS accepts the origin", self.headers(add(evil), "--origin-sent", evil)[1])
        self.assertIn("Security Observation: CORS accepts the origin", self.headers(add(evil, "false"), "--origin-sent", evil)[1])
        self.assertIn("Security Observation: CORS allows every origin", self.headers(add("*"))[1])
        self.assertIn("'null'", self.headers(add("null"))[1])
        self.assertIn("Not judged: CORS", self.headers(add("https://app.example.test"))[1])
        self.assertEqual(self.headers(add("https://app.example.test"), "--origin-sent", evil)[0], 0)

    def test_only_the_last_response_counts(self):
        redirect = "HTTP/1.1 301 Moved\nLocation: /x\nServer: nginx/1.18.0\n\n"
        self.assertEqual(self.headers(redirect + SAFE)[0], 0)

    def test_http_page_and_missing_cookie(self):
        self.assertIn("served over http", self.headers(SAFE, url="http://staging.example.test/")[1])
        self.assertIn("Not judged: cookie other", self.headers(SAFE, "--session-cookie", "other")[1])
        self.assertEqual(self.headers("not a response")[0], 2)

    def test_token(self):
        now = 1_800_000_000
        good = token({"alg": "RS256"}, {"iss": "a", "aud": "b", "iat": now, "exp": now + 900})
        code, out = call(http.main, "jwt", "--env", "T", env={"T": good})
        self.assertEqual(code, 0, out)
        self.assertNotIn(good[:20], out)
        hidden = "VALUE123"
        bad = token({"alg": "none"}, {"sub": "1", "user_password": hidden}, "")
        code, out = call(http.main, "jwt", stdin=bad)
        self.assertEqual(code, 1)
        for need in ("not signed", "no expiry", "no iss", "no aud", "user_password"):
            self.assertIn(need, out)
        self.assertNotIn("VALUE123", out)
        long = token({"alg": "HS256"}, {"iss": "a", "aud": "b", "iat": now, "exp": now + 86400 * 30})
        self.assertIn("lives 43200 minutes", call(http.main, "jwt", stdin=long)[1])
        for junk in ("", "abc", "a.b.c"):
            self.assertEqual(call(http.main, "jwt", stdin=junk)[0], 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
