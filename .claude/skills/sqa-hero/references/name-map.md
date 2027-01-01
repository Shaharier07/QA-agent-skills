# SQA name map: old name → new name

It lies inside `.claude/`, so a project that copies the system has it too.

All agents, skills and rules were renamed to the `sqa-` prefix on 1 January 2027. Nothing was removed or merged: each old name has exactly one new name, and the content behind it is the same.

**When you meet an old name** in a request, an older report, a project's testing memory or your own notes, use the new name from this table. The old names do not exist any more, so an old slash command such as `/qa-functional-testing` is now `/sqa-functional-test`.

**Kept on purpose:** the docs and script file names, `SQA-Evidence/`, the registry file `.env.test-data.local` and its variables `QA_<TYPE>_<NNN>_…`, and the older reports in `docs/QA-REORGANIZATION-REPORT.md` and `validation/`, which still show the old names.

## Naming standard

| Kind | Form | Examples |
|---|---|---|
| Agent | `sqa-<simple responsibility>` | `sqa-tester`, `sqa-security-lead` |
| Skill | `sqa-<testing method>`, usually ending in `-test` | `sqa-api-test`, `sqa-threat-model` |
| Rule | `sqa-<rule purpose>.md` | `sqa-security-scope.md` |

Lower-case kebab-case, short, in plain English. One name is used once across agents, skills and rules. Details belong in the description, not in the name. `scripts/validate_qa_system.py` checks this.

## Agents (40)

| Old name | New name |
|---|---|
| `qa-orchestration-coordinator` | `sqa-coordinator` |
| `qa-manager` | `sqa-manager` |
| `qa-lead` | `sqa-lead` |
| `test-architect` | `sqa-architect` |
| `project-context-analyzer` | `sqa-project-analyst` |
| `qa-test-planning-agent` | `sqa-test-planner` |
| `qa-test-analyst` | `sqa-test-analyst` |
| `qa-test-data-agent` | `sqa-test-data-manager` |
| `qa-environment-readiness-agent` | `sqa-environment-checker` |
| `qa-engineer` | `sqa-tester` |
| `sdet-automation-engineer` | `sqa-automation-engineer` |
| `qa-exploratory-testing-agent` | `sqa-exploratory-tester` |
| `qa-api-testing-agent` | `sqa-api-tester` |
| `calculation-logic-agent` | `sqa-calculation-tester` |
| `react-integration-agent` | `sqa-integration-tester` |
| `qa-edge-case-agent` | `sqa-edge-case-tester` |
| `qa-database-validation-agent` | `sqa-database-tester` |
| `qa-background-process-agent` | `sqa-background-tester` |
| `qa-security-testing-agent` | `sqa-security-lead` |
| `qa-web-security-agent` | `sqa-web-security` |
| `qa-api-security-agent` | `sqa-api-security` |
| `qa-vulnerability-assessment-agent` | `sqa-vulnerability-checker` |
| `qa-business-logic-security-agent` | `sqa-business-security` |
| `qa-mobile-security-agent` | `sqa-mobile-security` |
| `qa-reliability-recovery-agent` | `sqa-reliability-tester` |
| `qa-accessibility-agent` | `sqa-accessibility-tester` |
| `qa-visual-regression-agent` | `sqa-visual-tester` |
| `qa-cross-browser-agent` | `sqa-browser-tester` |
| `qa-performance-agent` | `sqa-performance-tester` |
| `responsive-theme-agent` | `sqa-responsive-tester` |
| `rtl-localization-agent` | `sqa-language-tester` |
| `qa-checker` | `sqa-checker` |
| `qa-evidence-validation-agent` | `sqa-evidence-checker` |
| `automation-code-review-agent` | `sqa-automation-reviewer` |
| `bug-reporting-agent` | `sqa-bug-reporter` |
| `qa-failure-triage-agent` | `sqa-failure-analyst` |
| `qa-regression-impact-agent` | `sqa-impact-analyst` |
| `qa-retest-validation-agent` | `sqa-retester` |
| `qa-coverage-audit-agent` | `sqa-coverage-checker` |
| `qa-reporting-agent` | `sqa-report-writer` |

## Skills (and their slash commands) (50)

| Old name | New name |
|---|---|
| `qa-hero-orchestrator` | `sqa-hero` |
| `qa-testing-methodology-strategist` | `sqa-test-strategy` |
| `qa-cpu-resource-guard` | `sqa-cpu-guard` |
| `qa-api-integration-testing` | `sqa-api-test` |
| `qa-contract-testing` | `sqa-contract-test` |
| `qa-websocket-testing` | `sqa-websocket-test` |
| `qa-functional-testing` | `sqa-functional-test` |
| `qa-autonomous-exploratory-testing` | `sqa-exploratory-test` |
| `qa-page-action-coverage` | `sqa-page-coverage` |
| `qa-edge-case-discovery` | `sqa-edge-case-test` |
| `qa-calculation-testing` | `sqa-calculation-test` |
| `qa-notification-testing` | `sqa-notification-test` |
| `qa-file-processing-testing` | `sqa-file-test` |
| `qa-audit-trail-validation` | `sqa-audit-trail-test` |
| `qa-data-integrity-testing` | `sqa-data-integrity-test` |
| `qa-data-migration-testing` | `sqa-data-migration-test` |
| `qa-test-data-preservation` | `sqa-test-data-registry` |
| `qa-accessibility-testing` | `sqa-accessibility-test` |
| `qa-auth-role-permission` | `sqa-permission-test` |
| `qa-threat-modeling` | `sqa-threat-model` |
| `qa-security-risk-scoring` | `sqa-risk-score` |
| `qa-authentication-security` | `sqa-login-security-test` |
| `qa-session-management-security` | `sqa-session-security-test` |
| `qa-multi-tenant-isolation` | `sqa-tenant-isolation-test` |
| `qa-owasp-web-security` | `sqa-web-security-test` |
| `qa-owasp-api-security` | `sqa-api-security-test` |
| `qa-injection-security-testing` | `sqa-injection-test` |
| `qa-security-misconfiguration` | `sqa-security-config-test` |
| `qa-sensitive-data-exposure` | `sqa-data-exposure-test` |
| `qa-business-logic-security` | `sqa-business-security-test` |
| `qa-file-upload-security` | `sqa-upload-security-test` |
| `qa-dependency-supply-chain-security` | `sqa-dependency-check` |
| `qa-secrets-detection` | `sqa-secret-scan` |
| `qa-mobile-app-security` | `sqa-mobile-security-test` |
| `qa-reliability-testing` | `sqa-reliability-test` |
| `qa-backup-recovery-testing` | `sqa-backup-recovery-test` |
| `qa-cross-browser-testing` | `sqa-browser-test` |
| `qa-responsive-testing` | `sqa-responsive-test` |
| `qa-theme-testing` | `sqa-theme-test` |
| `qa-rtl-language-testing` | `sqa-language-test` |
| `qa-visual-regression-testing` | `sqa-visual-test` |
| `qa-ui-ux-testing` | `sqa-ui-test` |
| `qa-performance-testing` | `sqa-performance-test` |
| `qa-screenshot-annotation` | `sqa-screenshot` |
| `qa-evidence-naming` | `sqa-evidence-naming` |
| `qa-drive-evidence` | `sqa-drive-upload` |
| `qa-issue-management` | `sqa-issue-tracking` |
| `qa-failure-root-cause-analysis` | `sqa-root-cause` |
| `qa-regression-testing` | `sqa-regression-test` |
| `qa-test-coverage-analysis` | `sqa-test-coverage` |

## Rules (7)

| Old name | New name |
|---|---|
| `universal-qa-rules.md` | `sqa-core-rules.md` |
| `agent-communication-rules.md` | `sqa-agent-coordination.md` |
| `evidence-rules.md` | `sqa-evidence-integrity.md` |
| `quality-gates.md` | `sqa-quality-gates.md` |
| `testing-modes.md` | `sqa-testing-modes.md` |
| `test-data-retention.md` | `sqa-test-data-preservation.md` |
| `security-testing-rules.md` | `sqa-security-scope.md` |
