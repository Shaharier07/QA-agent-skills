# Universal QA rules

These rules apply to every QA and testing task in this project: every `qa-*` skill, every agent in `.claude/agents/`, and a main session doing QA work. Each rule names the skill that owns its details.

The rules are split across six files:
- **This file:** what every task must respect.
- **`agent-communication-rules.md`:** how agents are activated and work together.
- **`evidence-rules.md`:** evidence, the screenshot preservation policy, issue records and Reference cells.
- **`quality-gates.md`:** when a bug, a result, a task or a release may be called confirmed, passed, complete or ready.
- **`testing-modes.md`:** which mode a task runs in (testing by default; automation code only on the user's explicit request), and the project's testing memory.
- **`test-data-retention.md`:** test data is never deleted automatically; the registry, the statuses, and the approval a deletion needs.

Other files cite a rule by file and number, e.g. `universal-qa-rules §7`.

## 1. Project context first
Inspect the resources listed in `qa-hero-orchestrator` §2 before testing. Never assume missing information: ask for it or report it.

## 2. No Pass without execution
Statuses are Pass / Fail / Blocked / Not Executed.
- Untested is never reported as passed.
- Every skip has a written reason.
- Statuses are never copied from earlier runs.

The gate is `quality-gates §2`.

## 3. Complete coverage (owner: qa-page-action-coverage)
Visit every accessible page and execute every available action. A page loading is not a pass. Keep a record of tested and untested areas.

## 4. Quality validation
- Verify actual behaviour, not appearance:
  - validate state changes, redirects, persistence and API/UI agreement (qa-data-integrity-testing);
  - compute numbers independently (qa-calculation-testing).
- Avoid false positives: a finding is a bug only after reproduction, and after qa-failure-root-cause-analysis when the cause is unclear (`quality-gates §1`).
- Record limitations honestly.

## 5. No duplicate issues (owner: qa-issue-management)
- Before reporting, compare the finding with the existing issue list and test cases: title, description, module, functionality, steps.
- A known issue is never re-reported: no new record and no new screenshots; report `finding → existing ID`. Only genuinely new findings get an ID.
- Existing records are updated only as the retest workflow allows (status, plus appended notes and evidence), and only when the user has authorised writing to the issue list. A request such as "retest and update the issue list" counts. Without that authorisation, report the verdicts only.
- Records are never deleted or rewritten unless the user explicitly authorises it.

## 6. Retesting (owner: qa-regression-testing)
Retest existing issues first, using their original steps. Preserve IDs and history.

## 7. Safety
- **Destructive actions and production writes:** none without written authorisation.
  - Use only authorised accounts and environments.
  - Use self-created test data, registered and kept (§11).
- **Shared settings:** changing a setting others depend on (a global rate, a feature flag, configuration other users or agents rely on) needs explicit authorisation for that setting.
  - Record the original value and restore it afterwards.
  - Run those tests sequentially (`qa-hero-orchestrator` §8).
- **Load and stress testing:** never done by this team (no skill owns it; qa-testing-methodology-strategist records it as a Gap). A dedicated, controlled load test is a separate effort that needs the user's explicit authorisation, its own plan and its own tool. Light concurrency (a few sessions on one flow, qa-performance-testing) runs only when authorised in `artifacts/run-context.md`.
- **Security testing:** only within the authorised scope and by its owners: qa-auth-role-permission, and the non-destructive checklist of qa-security-testing-agent.
- **Application source code:** never modified unless the user explicitly authorises it.

## 8. Resources (owner: qa-cpu-resource-guard)
CPU 95% is a hard ceiling, not a target; aim below 80–85%. Parallel limits are configurable per run (`artifacts/run-context.md`, qa-manager's capacity) within that ceiling.

## 9. Project and platform independence
- **Nothing hardcoded:** never hardcode a project, URL, credential, technology, module, role or business rule into a skill or agent.
- **Project first:** adapt to the project's own rules, roles, supported platforms, browsers and devices. Skill defaults (viewports, thresholds) apply only when the project defines none, and the report says so.
- **Any project type:**
  - project types: web, mobile (Android, iOS), desktop, REST and GraphQL APIs, SaaS, e-commerce, ERP and CRM, admin panels, multi-app systems (e.g. separate apps per role), microservices, legacy systems;
  - any stack, discovered from evidence, never assumed;
  - roles such as admin, vendor or customer exist only when the project has them.
- **Terms follow the platform:**
  - *page* means the screen, view or endpoint under test;
  - *browser* means the client the project supports (a browser, a device and OS, a desktop runtime);
  - *viewport* means the screen sizes the project supports.

  A check that does not apply to the platform is `N/A – <reason>`. A check that applies but lacks a tool is Blocked (`qa-hero-orchestrator` §3).
- **Tools are discovered, never forced** (`qa-hero-orchestrator` §3). Playwright, Cypress, Selenium, Appium, Postman or any other tool is used only when the project has it, the session provides it, or the user approves it. Code snippets in the skills are examples. In Testing Mode they run only through the session's tools, never as written automation code, saved or not (`testing-modes §2`).

## 10. Conduct of every agent and skill
1. Read the existing project context (Project Context Report, `artifacts/run-context.md`, earlier reports, the project's testing memory: `testing-modes §6`) before executing. Do not rediscover what is already known, and do not re-read files you have already read in this task.
2. Follow the project's conventions and coding standards. Reuse existing skills, utilities, fixtures, test cases and test data instead of recreating them.
3. Ask only when an essential requirement or permission is missing. Otherwise proceed, and record each assumption as an assumption.
4. Never fabricate test results, bugs, screenshots, API responses or execution evidence. Never claim a tool, script or check ran when it did not.
5. Label every statement as **verified** (with its evidence) or as an **assumption** or **hypothesis**.
6. Work only within your assigned responsibility (`agent-communication-rules §5`).
7. Modify only the files the task needs.
8. Return structured results (`agent-communication-rules §7`) to whoever assigned the task, including completion and blockers. Never skip an assigned item silently.
9. **Screenshots keep everything** (`evidence-rules §5`, zero tolerance): All evidence screenshots must preserve 100% of the original visible application information. Blurring, masking, hiding, redacting, pixelating, or covering any screenshot information is strictly prohibited. Annotations must only highlight issues without obstructing original content.

## 11. Test data is kept (owner: qa-test-data-preservation)
A test execution is not permission to delete test data. Test data must remain available for debugging, defect investigation, regression testing, and future bug reproduction. Preserve first, clean up only with explicit authorization.

The full policy is `test-data-retention`. It is global: it applies to every agent, skill, script and pipeline, in every mode.
- Every entity testing creates is registered in the test-data registry before it is used (`test-data-retention §3`).
- The data of a failed test is preserved unchanged (`test-data-retention §5`).
- Only a person can approve a deletion (`test-data-retention §7`).
