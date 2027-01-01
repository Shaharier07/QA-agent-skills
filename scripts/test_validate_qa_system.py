#!/usr/bin/env python3
"""Tests of the static validator: seed one error at a time into a copy of the system and check that it is found.

    python3 scripts/test_validate_qa_system.py

Standard library only. The repository itself is never changed; nothing is sent anywhere.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
AGENTS, SKILLS, RULES = ".claude/agents/", ".claude/skills/", ".claude/rules/"
WEB, LEAD, COORD = AGENTS + "05-specialist-testing/sqa-web-security.md", AGENTS + "05-specialist-testing/sqa-security-lead.md", AGENTS + "orchestration/sqa-coordinator.md"
HERO, CHECKER = SKILLS + "sqa-hero/SKILL.md", AGENTS + "06-evidence-validation/sqa-checker.md"


class Validator(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name) / "copy"
        self.root.mkdir()
        for d in (".claude", "docs", "scripts"):
            shutil.copytree(REPO / d, self.root / d, ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("README.md", ".gitignore"):
            shutil.copy(REPO / f, self.root / f)

    def tearDown(self):
        self.tmp.cleanup()

    def run_validator(self):
        p = subprocess.run([sys.executable, "-B", "scripts/validate_qa_system.py"], cwd=self.root, capture_output=True, text=True)
        self.assertNotIn("Traceback", p.stderr, p.stderr)
        return p.returncode, p.stdout

    def change(self, path, old, new, count=1):
        f = self.root / path
        t = f.read_text(encoding="utf-8")
        self.assertIn(old, t, f"the seed text is not in {path}")
        f.write_text(t.replace(old, new, count) if count else t.replace(old, new), encoding="utf-8")

    def found(self, *expected):
        """The validator fails and names each expected text."""
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        for e in expected:
            self.assertIn(e, out)

    # ---- control
    def test_the_system_is_clean(self):
        code, out = self.run_validator()
        self.assertEqual((code, "NO PROBLEMS" in out), (0, True), out)

    # ---- naming
    def test_old_name_comes_back(self):
        self.change(WEB, "sqa-injection-test", "qa-injection-security-testing", 0)
        self.found("old name qa-injection-security-testing")

    def test_old_rule_name_comes_back(self):
        self.change(LEAD, "sqa-quality-gates", "quality-gates")
        self.found("old name quality-gates")

    def test_skill_without_the_prefix(self):
        (self.root / SKILLS / "sqa-theme-test").rename(self.root / SKILLS / "theme-test")
        self.change(SKILLS + "theme-test/SKILL.md", "name: sqa-theme-test", "name: theme-test")
        self.found("skill theme-test: not in the form sqa-<name>", "skill sqa-theme-test does not exist")

    def test_one_name_used_twice(self):
        shutil.copytree(self.root / SKILLS / "sqa-theme-test", self.root / SKILLS / "sqa-tester")
        self.found("sqa-tester: the name is used more than once")

    def test_name_map_points_nowhere(self):
        self.change(SKILLS + "sqa-hero/references/name-map.md", "`sqa-theme-test`", "`sqa-themes-test`")
        self.found("points to sqa-themes-test, which does not exist")

    # ---- references
    def test_unknown_reference(self):
        self.change(HERO, "sqa-test-coverage", "sqa-coverage-magic")
        self.found("unknown reference sqa-coverage-magic")

    def test_rule_section_that_does_not_exist(self):
        self.change(WEB, "sqa-security-scope §1", "sqa-security-scope §19")
        self.found("reference sqa-security-scope §19 does not exist")

    def test_agent_loads_a_missing_skill(self):
        shutil.rmtree(self.root / SKILLS / "sqa-injection-test")
        self.found("agent sqa-web-security: skill sqa-injection-test does not exist")

    def test_stale_mapping(self):
        self.change("docs/AGENT-SKILL-MAPPING.md", "sqa-tester", "sqa-testers")
        self.found("AGENT-SKILL-MAPPING.md is stale")

    # ---- orchestration
    def test_agent_that_can_start_agents(self):
        self.change(WEB, "disallowedTools: Agent\n", "")
        self.found("agent sqa-web-security: can start agents")

    def test_agent_without_an_owner_row(self):
        f = self.root / COORD
        t = f.read_text(encoding="utf-8")
        row = next(l for l in t.splitlines() if re.match(r"\|[^|]*\| sqa-web-security \| ", l))
        f.write_text(t.replace(row + "\n", "", 1), encoding="utf-8")
        self.found("ownership matrix")

    def test_checker_mapping_needs_the_exact_skill(self):
        self.change(CHECKER, "| sqa-web-security | web-security, injection,", "| sqa-web-security | web-security, inject,")
        self.found("checker mapping: sqa-web-security lacks inject")

    def test_final_report_loses_a_part(self):
        self.change(HERO, "## 11. Security Findings\n", "")
        self.found("the final report does not have the 18 parts in order")

    # ---- security
    def test_security_agent_without_the_gate(self):
        self.change(WEB, "security_scope.py", "the scope file", 0)
        self.found("agent sqa-web-security: security agent without 'security_scope.py'")

    def test_permanent_security_rule_reworded(self):
        self.change(RULES + "sqa-security-scope.md", "scoped and non-destructive by default", "scoped and careful by default")
        self.found("rules/sqa-security-scope: the permanent security rule is missing or reworded")

    def test_finding_class_removed(self):
        self.change(RULES + "sqa-security-scope.md", "| **Not Reproducible** |", "| Not Reproducible |")
        self.found("§3 does not define exactly the five classes")

    def test_category_missing_in_the_gate(self):
        self.change(SKILLS + "sqa-threat-model/scripts/security_scope.py", '"file-upload", ', "")
        self.found("security categories differ between the rule and the scope gate: ['file-upload']")

    def test_skill_without_negative_scenarios(self):
        self.change(SKILLS + "sqa-injection-test/SKILL.md", "| Negative |", "| Other |", 0)
        self.found("skill sqa-injection-test: missing '| Negative |'")

    def test_tool_removed(self):
        (self.root / SKILLS / "sqa-secret-scan/scripts/scan_secrets.py").unlink()
        self.found("the tool scripts/scan_secrets.py is missing")

    # ---- evidence and test data
    def test_screenshot_rule_reworded(self):
        self.change(RULES + "sqa-evidence-integrity.md", "strictly prohibited", "discouraged", 0)
        self.found("rules/sqa-evidence-integrity: the permanent screenshot rule is missing or reworded")

    def test_wording_that_allows_masking(self):
        self.change(WEB, "## 9. Output Format", "- Before sharing, blur the sensitive fields.\n\n## 9. Output Format")
        self.found("wording that allows masking")

    def test_wording_that_allows_cleanup(self):
        self.change(WEB, "## 9. Output Format", "- At the end, delete the test users after the run.\n\n## 9. Output Format")
        self.found("wording that allows automatic cleanup")

    def test_registry_not_ignored_by_git(self):
        self.change(".gitignore", ".env.test-data.local", "other.local", 0)
        self.found(".gitignore: the test-data registry is not ignored")

    def test_automation_without_a_mode(self):
        self.change(AGENTS + "04-functional-execution/sqa-automation-engineer.md", "never in Testing Mode", "when useful")
        self.found("agent sqa-automation-engineer: description does not limit it")


if __name__ == "__main__":
    unittest.main()
