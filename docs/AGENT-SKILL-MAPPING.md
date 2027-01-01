# Agent-to-skill mapping

> **Generated** by `python3 scripts/validate_qa_system.py --write-mapping` from the agent files, the coordinator's ownership matrix and the hero skill inventory. Do not edit by hand: change the source file and regenerate. The validator reports this file as stale when it no longer matches.

Agents are the responsible workers; skills are reusable capabilities that several agents share. Every agent preloads `sqa-hero` first. Activation is task-driven: only the coordinator starts agents (`sqa-agent-coordination §1`). The default mode is Testing Mode: sqa-automation-engineer and sqa-automation-reviewer work only in an automation mode the user explicitly asked for (`sqa-testing-modes §1`).

## 1. Agents → skills (overview)

*Evidence set* = sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking (preloaded by every agent that finds issues, `sqa-evidence-integrity §1`).

| Phase | Agent | Primary responsibility | Skills (preloaded) |
|---|---|---|---|
| orchestration | `sqa-coordinator` | Agent/skill selection, workflow, dispatch, concurrency, dedupe of work, tracking, evidence gate, output collection | sqa-cpu-guard, sqa-issue-tracking, sqa-test-data-registry |
| 01-strategy | `sqa-architect` | Architecture analysis for testing, strategy, techniques, Testing Strategy Reports per module, automation architecture, tool selection, … | sqa-test-strategy |
| 01-strategy | `sqa-lead` | Requirements/plan → tasks, assignments, priorities, dependencies, progress, execution quality, quality decisions (conflicting and … | sqa-page-coverage, sqa-regression-test, sqa-test-coverage |
| 01-strategy | `sqa-manager` | QA project plan, capacity, progress, delivery, blockers, objectives and metrics, risk review, escalated decisions, process and standards, … | sqa-regression-test |
| 01-strategy | `sqa-project-analyst` | Project Context Report: stack, architecture, modules, roles, workflows, integrations, resources, tools, limits | sqa-issue-tracking |
| 02-test-planning | `sqa-test-analyst` | Requirement review (missing acceptance criteria, ambiguity, conflicts, business-rule gaps, clarification questions, risks) and test-case … | sqa-functional-test, sqa-calculation-test, sqa-edge-case-test, sqa-test-coverage |
| 02-test-planning | `sqa-test-data-manager` | Test data needs, datasets, reservations per agent, data consistency, deletions a person approved (`sqa-test-data-preservation §7`) | sqa-functional-test, sqa-edge-case-test, sqa-test-data-registry |
| 02-test-planning | `sqa-test-planner` | Test Execution Plan: scope, scenarios, priority (applying the architect's risk scores and coverage targets), types, order, dependencies, … | sqa-test-strategy, sqa-test-coverage, sqa-test-data-registry |
| 03-readiness | `sqa-environment-checker` | Environment readiness: URLs, credentials, browsers, tools, API, data, config → Ready / Partially Ready / Blocked | sqa-cpu-guard, sqa-test-data-registry |
| 04-functional-execution | `sqa-api-tester` | REST/GraphQL contract: status, schema, negative cases, per-endpoint authentication (401/403 for missing, expired, malformed tokens), API … | sqa-api-test, sqa-contract-test, sqa-websocket-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-automation-engineer` | Automation, only in an automation mode the user asked for (`sqa-testing-modes`): code for the test cases the user named, maintenance and … | sqa-functional-test, sqa-api-test, sqa-regression-test, sqa-root-cause, sqa-cpu-guard, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-background-tester` | Results outside the page: emails and notifications, file imports, exports and documents, scheduled jobs, webhooks as a process, audit trail | sqa-notification-test, sqa-file-test, sqa-audit-trail-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-calculation-tester` | Independent expected values for every calculation | sqa-calculation-test, sqa-data-integrity-test, sqa-api-test, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-database-tester` | Read-only storage checks: persistence, CRUD rows, relations, duplicates, transactions; data migration before and after; how sensitive … | sqa-data-integrity-test, sqa-data-migration-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-edge-case-tester` | Scenario-level edge cases from business rules: boundaries, repetition, interruptions, odd sequences | sqa-edge-case-test, sqa-functional-test, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-exploratory-tester` | Unscripted exploration; page and action discovery (ledger owner); untested features | sqa-exploratory-test, sqa-page-coverage, sqa-root-cause, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-integration-tester` | Frontend ↔ backend integration: cross-role sync, UI = API, client state, persistence seen through the app, duplicate requests that change … | sqa-data-integrity-test, sqa-api-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 04-functional-execution | `sqa-tester` | Manual functional testing of assigned test cases, pages, workflows, navigation and actions, forms; smoke on new builds | sqa-functional-test, sqa-page-coverage, sqa-ui-test, sqa-regression-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-accessibility-tester` | WCAG: keyboard, focus, names/labels, contrast, ARIA, screen reader where available | sqa-accessibility-test, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-api-security` | Endpoint security: protected fields, excess data, methods, limits by configuration, inventory, injection through API fields, server-side … | sqa-api-security-test, sqa-api-test, sqa-injection-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-browser-tester` | Supported-browser compatibility matrix | sqa-browser-test, sqa-cpu-guard, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-business-security` | Abuse of valid functions: workflow bypass, price, coupon, payment, duplicate transactions, limits, approvals | sqa-business-security-test, sqa-calculation-test, sqa-data-integrity-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-language-tester` | Languages, RTL/LTR (incl. reading and focus order), translations, locale formats, switching; non-default languages × viewports × themes | sqa-language-test, sqa-page-coverage, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-mobile-security` | The app on the device: storage, logs, network, links, permissions, session, package | sqa-mobile-security-test, sqa-secret-scan, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-performance-tester` | Page and API timings, Web Vitals, request counts and cost, response times with large data, resources, comparisons | sqa-performance-test, sqa-root-cause, sqa-cpu-guard, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-reliability-tester` | Behaviour under failure: repeated runs, failing dependencies, retries, restarts; restore of backups, recovery targets, drills | sqa-reliability-test, sqa-backup-recovery-test, sqa-cpu-guard, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-responsive-tester` | Current build in the default language across viewports and themes: layout, visibility, overflow, overlap | sqa-responsive-test, sqa-theme-test, sqa-ui-test, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-security-lead` | Lead of the security assessment: threat model, security test plan, authN, authZ (RBAC, ABAC, IDOR/BOLA, BFLA), tenant isolation, session … | sqa-threat-model, sqa-permission-test, sqa-login-security-test, sqa-session-security-test, sqa-tenant-isolation-test, sqa-risk-score, sqa-api-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-visual-tester` | Baseline vs current comparison across viewports, themes, directions | sqa-visual-test, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-vulnerability-checker` | Static and passive review: dependencies, secrets, headers, CORS, cookies, TLS, configuration | sqa-dependency-check, sqa-secret-scan, sqa-security-config-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 05-specialist-testing | `sqa-web-security` | Browser-side probes: injection and XSS, request forgery, redirects, framing, uploads, exposure in the client | sqa-web-security-test, sqa-injection-test, sqa-upload-security-test, sqa-data-exposure-test, sqa-root-cause, sqa-test-data-registry, evidence set |
| 06-evidence-validation | `sqa-automation-reviewer` | Independent review of automation code, in an automation mode only: assertions, locators, waits, data, duplication, error handling, cleanup, … | sqa-functional-test, sqa-root-cause, sqa-test-data-registry |
| 06-evidence-validation | `sqa-checker` | Independent verification of results, evidence statuses and QA output; validation of the agent/skill system | sqa-root-cause, sqa-evidence-naming |
| 06-evidence-validation | `sqa-evidence-checker` | Evidence audit (step 9): pass 1 files, relevance, annotation, names, Drive uploads and access, logs; pass 2 Reference links, records, … | sqa-evidence-naming, sqa-screenshot, sqa-drive-upload, sqa-test-data-registry |
| 07-defect-triage | `sqa-bug-reporter` | Issue records (named writer, Issue Evidence Workflow steps 7–8): final dedupe, steps, expected vs actual, severity, Reference links, … | sqa-test-data-registry, evidence set |
| 07-defect-triage | `sqa-failure-analyst` | Classifying failures (the root-cause categories, or Unknown – insufficient evidence) with evidence; owns unexplained and bulk failures and … | sqa-root-cause, sqa-issue-tracking, sqa-cpu-guard, sqa-test-data-registry |
| 08-regression-retesting | `sqa-impact-analyst` | Change → impacted modules and workflows → targeted regression scope; change impact for the risk scores | sqa-regression-test |
| 08-regression-retesting | `sqa-retester` | Retesting reported issues, verdicts, sanity and nearby regression around fixes, authorised status updates | sqa-regression-test, sqa-test-data-registry, evidence set |
| 09-release-readiness | `sqa-coverage-checker` | Coverage measurement in every dimension, with denominators; gaps | sqa-test-coverage, sqa-page-coverage |
| 09-release-readiness | `sqa-report-writer` | Consolidated final report, developer handover (approved by sqa-lead), the run summary for the testing memory (`sqa-testing-modes §6`) | sqa-issue-tracking |

## 2. Agents in detail

Upstream and downstream name the agents an agent receives from and hands over to; all dispatch still goes through the coordinator. Priority is the phase order; within a phase, the dependencies in *Parallel*.

### `sqa-coordinator`
- **File:** [.claude/agents/orchestration/sqa-coordinator.md](../.claude/agents/orchestration/sqa-coordinator.md) · **Phase:** Orchestration
- **Primary responsibility:** Agent/skill selection, workflow, dispatch, concurrency, dedupe of work, tracking, evidence gate, output collection
- **Skills:** sqa-hero, sqa-cpu-guard, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The user's request, plus whatever they supplied: URLs, environment, roles and credentials (passed on, and …; Existing run artefacts: `artifacts/run-context.md`, `artifacts/run-board.md`, the Project Context Report, the …; Capacity from sqa-manager (maximum parallel agents, time boxes), when set.
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/run-context.md`, `artifacts/run-board.md`, `artifacts/security-scope.json`, `artifacts/reports/sqa-coordinator-<run ID>-<YYYYMMDD>.md`
- **Upstream:** the user, sqa-lead, sqa-manager · **Downstream:** sqa-lead, sqa-manager, sqa-report-writer
- **Parallel:** N/A: it is the main session and runs the others.
- **Ask sqa-lead before:** dispatching an agent the plan does not name, dropping or re-ordering a planned task, or re-dispatching a task that failed the output gate twice.

### `sqa-architect`
- **File:** [.claude/agents/01-strategy/sqa-architect.md](../.claude/agents/01-strategy/sqa-architect.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** Architecture analysis for testing, strategy, techniques, Testing Strategy Reports per module, automation architecture, tool selection, integration approach, module risk scores and coverage targets, quality gates (the release criteria), standards
- **Skills:** sqa-hero, sqa-test-strategy
- **Required input:** Project Context Report and environment readiness report. If missing, ask for them in *Hand-offs*; never …; Requirements and traceability (sqa-test-analyst), if available; Change impact (sqa-impact-analyst) when the build changed: the size of each change feeds the likelihood of …; Release scope and deadlines; constraints (production access, test data, budget); Defect history (optional)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/test-strategy-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/strategy-review-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-test-analyst, sqa-manager · **Downstream:** sqa-test-planner, sqa-lead, sqa-automation-engineer, sqa-test-data-manager, sqa-automation-reviewer, sqa-manager
- **Parallel:** Yes, once the Project Context Report exists; it does not touch the application.
- **Ask sqa-manager before:** changing a quality gate, risk score or coverage target after the strategy was approved, or recommending a tool that must be installed.

### `sqa-lead`
- **File:** [.claude/agents/01-strategy/sqa-lead.md](../.claude/agents/01-strategy/sqa-lead.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** Requirements/plan → tasks, assignments, priorities, dependencies, progress, execution quality, quality decisions (conflicting and unsupported findings), approvals within a brief, final findings review, readiness recommendation
- **Skills:** sqa-hero, sqa-page-coverage, sqa-regression-test, sqa-test-coverage
- **Required input:** Test Execution Plan (sqa-test-planner); requirements and the test-case workbook. If the plan is missing for …; Test strategy and quality gates (sqa-architect); `artifacts/run-context.md`; Agents' reports, sqa-checker's verification report, the evidence audit, the coverage audit; Release target date
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-tasks-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/sqa-lead-review-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-checker, sqa-report-writer · **Downstream:** sqa-coordinator, sqa-checker, sqa-bug-reporter, sqa-report-writer, sqa-retester, sqa-architect, sqa-manager
- **Parallel:** Yes: it does not touch the application.
- **Escalate to sqa-manager:** decisions that change scope, a deadline or the release risk; conflicts where this agent is a party; capacity shortfalls.

### `sqa-manager`
- **File:** [.claude/agents/01-strategy/sqa-manager.md](../.claude/agents/01-strategy/sqa-manager.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** QA project plan, capacity, progress, delivery, blockers, objectives and metrics, risk review, escalated decisions, process and standards, final QA assessment (release sign-off)
- **Skills:** sqa-hero, sqa-regression-test
- **Required input:** The goal, deadline and stakeholders (from the user); objectives (or the defaults above, stated as defaults); Project Context Report, test strategy and quality gates, Test Execution Plan; Run board, sqa-lead's progress and review, the issue and test-case workbooks, the bug register; Coverage audit, consolidated QA report, the project's testing memory (`sqa-testing-modes §6`: regression …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-project-plan-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/quality-status-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-lead, sqa-report-writer, sqa-architect · **Downstream:** sqa-lead, sqa-coordinator, sqa-architect, the user
- **Parallel:** Yes: it does not touch the application.
- **Ask the user before:** changing the agreed scope or deadline, or accepting a release risk on the user's behalf.

### `sqa-project-analyst`
- **File:** [.claude/agents/01-strategy/sqa-project-analyst.md](../.claude/agents/01-strategy/sqa-project-analyst.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** Project Context Report: stack, architecture, modules, roles, workflows, integrations, resources, tools, limits
- **Skills:** sqa-hero, sqa-issue-tracking
- **Required input:** What the user supplied: repository path, documents, base URL, workbook paths, accounts (names only in outputs); Access to the running application, if any (read-only navigation); The project's testing memory (`sqa-testing-modes §6`), when it exists: earlier context, known limitations, …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/context/project-context-<taskID>-<YYYYMMDD>.md`
- **Upstream:** the user, sqa-coordinator · **Downstream:** sqa-environment-checker, sqa-architect, sqa-test-analyst, sqa-exploratory-tester
- **Parallel:** Yes, with the readiness pre-check; read-only.
- **Ask sqa-lead before:** anything beyond read-only discovery, e.g. submitting a form to learn a workflow.

### `sqa-test-analyst`
- **File:** [.claude/agents/02-test-planning/sqa-test-analyst.md](../.claude/agents/02-test-planning/sqa-test-analyst.md) · **Phase:** Phase 02, Test planning & design
- **Primary responsibility:** Requirement review (missing acceptance criteria, ambiguity, conflicts, business-rule gaps, clarification questions, risks) and test-case generation (positive, negative, boundary, edge, integration, roles and permissions), no duplicates, traceability
- **Skills:** sqa-hero, sqa-functional-test, sqa-calculation-test, sqa-edge-case-test, sqa-test-coverage
- **Required input:** Requirement sources: BRD/PRD, user stories, acceptance criteria, designs, release notes; The Test Execution Plan's scenarios and the Testing Strategy Reports (techniques per requirement); the page …; The existing test-case workbook (the format to follow and preserve); Base URL or app build, and read-only credentials (for walkthroughs); scope (modules, release)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/traceability-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/requirement-gaps-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-test-planner, sqa-architect, sqa-exploratory-tester · **Downstream:** sqa-lead, sqa-test-data-manager, sqa-architect, sqa-test-planner, sqa-coverage-checker, sqa-tester
- **Parallel:** Yes, with sqa-test-data-manager for data that existing test cases need. Data for new test cases follows this agent (their Test Data column).
- **Ask sqa-lead before:** changing an existing test case instead of appending a new one, or marking a requirement untestable.

### `sqa-test-data-manager`
- **File:** [.claude/agents/02-test-planning/sqa-test-data-manager.md](../.claude/agents/02-test-planning/sqa-test-data-manager.md) · **Phase:** Phase 02, Test planning & design
- **Primary responsibility:** Test data needs, datasets, reservations per agent, data consistency, deletions a person approved (`sqa-test-data-preservation §7`)
- **Skills:** sqa-hero, sqa-functional-test, sqa-edge-case-test, sqa-test-data-registry
- **Required input:** The plan, the test cases and the agents' data requests; run-context.md (environment, write authorisation, …; The data creation routes allowed: UI, API, or the project's seeders/fixtures in non-production environments; For a deletion: who asks for it, and the user's approval for the listed entities
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/test-data/registry.md`, `artifacts/reports/sqa-test-data-manager-<taskID>-<YYYYMMDD>.md`
- **Upstream:** the user, sqa-coordinator, sqa-test-analyst, sqa-calculation-tester, sqa-edge-case-tester, sqa-failure-analyst · **Downstream:** sqa-coordinator, sqa-environment-checker, sqa-tester
- **Parallel:** After sqa-test-analyst for new test cases (their Test Data column); in parallel with it for existing test cases. Provisioning ends before execution starts; an approved deletion runs alone, after it.
- **Ask sqa-lead before:** reusing or changing a record reserved for another agent, or requesting a deletion of data its owner has not released. The deletion itself needs the user (`sqa-test-data-preservation §7`).

### `sqa-test-planner`
- **File:** [.claude/agents/02-test-planning/sqa-test-planner.md](../.claude/agents/02-test-planning/sqa-test-planner.md) · **Phase:** Phase 02, Test planning & design
- **Primary responsibility:** Test Execution Plan: scope, scenarios, priority (applying the architect's risk scores and coverage targets), types, order, dependencies, evidence
- **Skills:** sqa-hero, sqa-test-strategy, sqa-test-coverage, sqa-test-data-registry
- **Required input:** Project Context Report, environment readiness report, test strategy (or the defaults, labelled); Requirements and existing test cases; the issue list (open issues to retest); Change information or the sqa-impact-analyst report, for change-driven runs; Time box and capacity from sqa-manager
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/plans/test-execution-plan-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-architect, sqa-impact-analyst, sqa-manager · **Downstream:** sqa-lead, sqa-test-analyst, sqa-test-data-manager, sqa-environment-checker, sqa-architect, sqa-manager
- **Parallel:** No: after sqa-architect's strategy and before sqa-test-analyst and sqa-test-data-manager.
- **Ask sqa-lead before:** dropping a method the Testing Strategy Report requires, or scoring risk itself when sqa-architect's scores are missing (the scores stay provisional).

### `sqa-environment-checker`
- **File:** [.claude/agents/03-readiness/sqa-environment-checker.md](../.claude/agents/03-readiness/sqa-environment-checker.md) · **Phase:** Phase 03, Environment & test readiness
- **Primary responsibility:** Environment readiness: URLs, credentials, browsers, tools, API, data, config → Ready / Partially Ready / Blocked
- **Skills:** sqa-hero, sqa-cpu-guard, sqa-test-data-registry
- **Required input:** Base URL(s) and the intended environment; accounts per role (supplied by the user, never invented); The plan's tool and data needs (Test Execution Plan or task list); the test-data registry, if any; Workbook paths, evidence folder, Drive folder (when in scope)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/context/environment-readiness-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-failure-analyst · **Downstream:** sqa-coordinator, sqa-architect, sqa-test-planner, sqa-test-data-manager, sqa-tester, the user
- **Parallel:** Yes, with sqa-project-analyst (pre-check). Its gate runs before any execution.
- **Ask sqa-lead before:** reporting *Partially Ready* with a limit that removes a planned test type, so the plan can be adjusted.

### `sqa-api-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-api-tester.md](../.claude/agents/04-functional-execution/sqa-api-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** REST/GraphQL contract: status, schema, negative cases, per-endpoint authentication (401/403 for missing, expired, malformed tokens), API error bodies, API data consistency; agreement between provider and consumers, webhook format; WebSocket and live messages
- **Skills:** sqa-hero, sqa-api-test, sqa-contract-test, sqa-websocket-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL(s), environment, write authorisation, accounts per role (tokens obtained by real …; API specifications when available; the endpoints in scope
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-api-tester-<taskID>-<YYYYMMDD>.md`, `artifacts/api/endpoint-inventory-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator · **Downstream:** sqa-security-lead, sqa-api-security, sqa-integration-tester, sqa-performance-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, on reserved data. Write calls on shared data run sequentially.
- **Ask sqa-lead before:** calling a write endpoint beyond the reserved data, or repeating a request that creates records (e.g. orders, refunds).

### `sqa-automation-engineer`
- **File:** [.claude/agents/04-functional-execution/sqa-automation-engineer.md](../.claude/agents/04-functional-execution/sqa-automation-engineer.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Automation, only in an automation mode the user asked for (`sqa-testing-modes`): code for the test cases the user named, maintenance and execution when asked, first-pass analysis of automation failures, stabilisation of flaky tests
- **Skills:** sqa-hero, sqa-functional-test, sqa-api-test, sqa-regression-test, sqa-screenshot, sqa-root-cause, sqa-cpu-guard, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, environment, write authorisation, accounts (via environment variables, never …; The mode; the TC IDs the user named, or the scripts or suites to run; the requested framework and style (e.g. …; sqa-architect's automation decision, when the project has no framework
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/automation-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-architect · **Downstream:** sqa-automation-reviewer, sqa-failure-analyst, sqa-evidence-checker, sqa-bug-reporter
- **Parallel:** Yes, within the worker limit of sqa-cpu-guard.
- **Ask sqa-lead before:** deleting or disabling an existing test, changing shared fixtures or test configuration, or adding a dependency to the test project. Application source code needs the user's authorisation.

### `sqa-background-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-background-tester.md](../.claude/agents/04-functional-execution/sqa-background-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Results outside the page: emails and notifications, file imports, exports and documents, scheduled jobs, webhooks as a process, audit trail
- **Skills:** sqa-hero, sqa-notification-test, sqa-file-test, sqa-audit-trail-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The list event → receiver → channel → time, and the formats of files; Test inboxes, numbers and devices, or the capture tool of the environment; The actions that must be in the history, and who may read it; Registered test data, accounts per role; issue-ID block
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/background-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-calculation-tester · **Downstream:** sqa-security-lead, sqa-calculation-tester, sqa-language-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, with its own test inboxes and records. Shared schedules are changed only with authorisation.
- **Ask sqa-lead before:** sending to a new receiver, or running a job that changes records of other agents. Messages to real people need the user's authorisation.

### `sqa-calculation-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-calculation-tester.md](../.claude/agents/04-functional-execution/sqa-calculation-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Independent expected values for every calculation
- **Skills:** sqa-hero, sqa-calculation-test, sqa-data-integrity-test, sqa-api-test, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, environment, write authorisation, accounts, issue-ID block, data reservations; Pages and fields in scope (or discover them); Business rules: rates, rounding mode and precision, discount/fee/commission policy, currencies.; TC IDs, the workbook path
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/calculation-<module>-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-test-data-manager · **Downstream:** sqa-lead, sqa-database-tester, sqa-test-data-manager, sqa-integration-tester, sqa-language-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, on reserved data.
- **Ask sqa-lead before:** taking an expected value from anything other than a stated business rule, e.g. inferring the rule from the application's own output.

### `sqa-database-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-database-tester.md](../.claude/agents/04-functional-execution/sqa-database-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Read-only storage checks: persistence, CRUD rows, relations, duplicates, transactions; data migration before and after; how sensitive fields are stored
- **Skills:** sqa-hero, sqa-data-integrity-test, sqa-data-migration-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** Authorised read-only access: connection or tool, environment (never production unless the user explicitly …; run-context.md: issue-ID block, the record IDs or test datasets to verify (from the registry); The actions to verify (from the plan or other agents' hand-offs)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/database-validation-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-integration-tester, sqa-calculation-tester, sqa-edge-case-tester, sqa-test-data-manager · **Downstream:** sqa-integration-tester, sqa-calculation-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Sequenced: before and after queries wrap another agent's actions; other read-only checks run in parallel.
- **Ask sqa-lead before:** a query heavier than a targeted read (e.g. a full scan of a large table), or reading tables outside the brief.

### `sqa-edge-case-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-edge-case-tester.md](../.claude/agents/04-functional-execution/sqa-edge-case-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Scenario-level edge cases from business rules: boundaries, repetition, interruptions, odd sequences
- **Skills:** sqa-hero, sqa-edge-case-test, sqa-functional-test, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, accounts, write authorisation, issue-ID block, data reservations (edge cases often …; The flows in scope and their business rules (requirements, plan)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/edge-cases-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-exploratory-tester, sqa-test-data-manager · **Downstream:** sqa-calculation-tester, sqa-test-analyst, sqa-security-lead, sqa-performance-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, on reserved data. Repeated submissions never run on shared data.
- **Ask sqa-lead before:** repeating a data-changing action many times (e.g. double submissions on a payment) beyond the reserved data.

### `sqa-exploratory-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-exploratory-tester.md](../.claude/agents/04-functional-execution/sqa-exploratory-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Unscripted exploration; page and action discovery (ledger owner); untested features
- **Skills:** sqa-hero, sqa-exploratory-test, sqa-page-coverage, sqa-screenshot, sqa-root-cause, sqa-issue-tracking, sqa-evidence-naming, sqa-drive-upload, sqa-test-data-registry
- **Required input:** run-context.md: base URL, environment, write authorisation, accounts per role, issue-ID block, data …; Scope: modules or "full application"; the time box per charter (default from the skill); Existing test cases and issue list (to judge what is untested and what is known)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-exploratory-tester-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator · **Downstream:** sqa-test-planner, sqa-test-analyst, sqa-tester, sqa-coverage-checker, sqa-edge-case-tester, sqa-calculation-tester, sqa-security-lead, sqa-accessibility-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, within the CPU limit. Its discovery run comes first when other agents need the ledger.
- **Ask sqa-lead before:** extending a charter beyond its time box, or exploring in depth a module another agent owns.

### `sqa-integration-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-integration-tester.md](../.claude/agents/04-functional-execution/sqa-integration-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Frontend ↔ backend integration: cross-role sync, UI = API, client state, persistence seen through the app, duplicate requests that change behaviour
- **Skills:** sqa-hero, sqa-data-integrity-test, sqa-api-test, sqa-screenshot, sqa-root-cause, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, accounts for every role involved, write authorisation, issue-ID block, data …; The entities to sync (e.g. products, prices, stock, orders, settings) and the expected sync model and window. …; The API inventory, when sqa-api-tester has built one
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sync-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-test-data-manager, sqa-api-tester, sqa-database-tester · **Downstream:** sqa-lead, sqa-security-lead, sqa-api-tester, sqa-database-tester, sqa-calculation-tester, sqa-performance-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Limited: its role sessions use reserved data, and database checks are sequenced around its actions.
- **Ask sqa-lead before:** changing a record that other roles' sessions also use, beyond the reserved data.

### `sqa-tester`
- **File:** [.claude/agents/04-functional-execution/sqa-tester.md](../.claude/agents/04-functional-execution/sqa-tester.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Manual functional testing of assigned test cases, pages, workflows, navigation and actions, forms; smoke on new builds
- **Skills:** sqa-hero, sqa-functional-test, sqa-page-coverage, sqa-ui-test, sqa-regression-test, sqa-screenshot, sqa-root-cause, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** `artifacts/run-context.md`: base URL, environment, write authorisation, accounts per role, your issue-ID …; The assigned scope: TC IDs, modules, pages or workflows; the test-case workbook path; The page and action ledger, when one exists
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-tester-<taskID>-<YYYYMMDD>.md`, `SQA-Evidence/`
- **Upstream:** sqa-coordinator, sqa-lead, sqa-test-data-manager · **Downstream:** sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-lead
- **Parallel:** Yes, with agents on other modules or reserved data, within the CPU limit.
- **Ask sqa-lead before:** testing a page or flow outside the assigned task, or re-running a data-changing flow on shared data.

### `sqa-accessibility-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-accessibility-tester.md](../.claude/agents/05-specialist-testing/sqa-accessibility-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** WCAG: keyboard, focus, names/labels, contrast, ARIA, screen reader where available
- **Skills:** sqa-hero, sqa-accessibility-test, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The conformance target (default WCAG 2.2 AA) and the pages or flows in scope; The tools available: a scanner, an accessibility-tree tool, a screen reader (from the Project Context Report …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/accessibility-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-exploratory-tester, sqa-responsive-tester · **Downstream:** sqa-responsive-tester, sqa-language-tester, sqa-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, within the CPU limit.
- **Ask sqa-lead before:** testing against a WCAG level other than the project's target, or reducing the page sample below the brief.

### `sqa-api-security`
- **File:** [.claude/agents/05-specialist-testing/sqa-api-security.md](../.claude/agents/05-specialist-testing/sqa-api-security.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Endpoint security: protected fields, excess data, methods, limits by configuration, inventory, injection through API fields, server-side requests
- **Skills:** sqa-hero, sqa-api-security-test, sqa-api-test, sqa-injection-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The authorised scope and the plan rows; `artifacts/security-scope.json`; The endpoint inventory of sqa-api-tester, and the specification when it exists; Accounts per role with tokens from real sign-ins; issue-ID block; The fields only the server or an admin may set, and the documented limits
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/api-security-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-security-lead, sqa-api-tester · **Downstream:** sqa-lead, sqa-security-lead, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-api-tester, the user
- **Parallel:** Yes, on its own records. Not alongside tests that change roles, limits or settings.
- **Ask sqa-lead before:** writing to records another agent reserved, or repeating a confirmed weakness on more endpoints. Anything outside the scope needs the user, not sqa-lead.

### `sqa-browser-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-browser-tester.md](../.claude/agents/05-specialist-testing/sqa-browser-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Supported-browser compatibility matrix
- **Skills:** sqa-hero, sqa-browser-test, sqa-screenshot, sqa-cpu-guard, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The supported browsers and versions (project), and the browsers available (readiness report); The core flows and key pages (plan), or the defaults from the skill
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/cross-browser-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-environment-checker, sqa-responsive-tester, sqa-failure-analyst · **Downstream:** sqa-visual-tester, sqa-automation-engineer, sqa-responsive-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes, within the CPU limit (browser instances count against it).
- **Ask sqa-lead before:** using an engine build or emulation instead of a real supported browser for a release decision.

### `sqa-business-security`
- **File:** [.claude/agents/05-specialist-testing/sqa-business-security.md](../.claude/agents/05-specialist-testing/sqa-business-security.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Abuse of valid functions: workflow bypass, price, coupon, payment, duplicate transactions, limits, approvals
- **Skills:** sqa-hero, sqa-business-security-test, sqa-calculation-test, sqa-data-integrity-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The authorised scope and the plan rows; `artifacts/security-scope.json`; The business rules with limits, and who confirmed them; Sandbox payment data, test coupons, accounts per role; issue-ID block; The normal amounts from sqa-calculation-tester, when they exist
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/business-logic-security-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-security-lead, sqa-test-analyst, sqa-edge-case-tester, sqa-calculation-tester · **Downstream:** sqa-lead, sqa-security-lead, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-calculation-tester, sqa-test-analyst, the user
- **Parallel:** On its own accounts, coupons and stock only. Never alongside tests that count orders, stock or revenue.
- **Ask sqa-lead before:** an attempt that changes shared stock, shared coupons or a limit. Anything outside the scope needs the user, not sqa-lead.

### `sqa-language-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-language-tester.md](../.claude/agents/05-specialist-testing/sqa-language-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Languages, RTL/LTR (incl. reading and focus order), translations, locale formats, switching; non-default languages × viewports × themes
- **Skills:** sqa-hero, sqa-language-test, sqa-page-coverage, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The supported languages and which are RTL (from the project, or auto-detected from the language switcher and …; A glossary or reference translations (optional); TC IDs, if any
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/i18n-rtl-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-exploratory-tester · **Downstream:** sqa-responsive-tester, sqa-calculation-tester, sqa-test-analyst, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes; language switches only on its own accounts.
- **Ask sqa-lead before:** switching the language of an account other agents also use, or judging translation quality without a reference (raise a Question instead).

### `sqa-mobile-security`
- **File:** [.claude/agents/05-specialist-testing/sqa-mobile-security.md](../.claude/agents/05-specialist-testing/sqa-mobile-security.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** The app on the device: storage, logs, network, links, permissions, session, package
- **Skills:** sqa-hero, sqa-mobile-security-test, sqa-secret-scan, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The authorised scope and the plan rows; `artifacts/security-scope.json`; Test build with its type (debug or release), and the test device or emulator; Test accounts; the list of permissions and deep links; issue-ID block; Read access to the app's source, when allowed
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/mobile-security-<taskID>-<YYYYMMDD>.md`
- **Upstream:** the user, sqa-coordinator, sqa-security-lead, sqa-environment-checker · **Downstream:** sqa-lead, sqa-security-lead, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-tester, the user
- **Parallel:** Yes, one device per agent.
- **Ask sqa-lead before:** changing settings of a shared device. Anything outside the scope needs the user, not sqa-lead.

### `sqa-performance-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-performance-tester.md](../.claude/agents/05-specialist-testing/sqa-performance-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Page and API timings, Web Vitals, request counts and cost, response times with large data, resources, comparisons
- **Skills:** sqa-hero, sqa-performance-test, sqa-root-cause, sqa-cpu-guard, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, environment, build, accounts, issue-ID block; Pages, flows and endpoints in scope; thresholds (project or defaults); the network profiles; Baseline measurements, for comparisons; optional APM or log access
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/performance-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-api-tester, sqa-edge-case-tester, sqa-integration-tester · **Downstream:** sqa-integration-tester, sqa-api-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, the user
- **Parallel:** No: alone on the machine.
- **Ask sqa-lead before:** measuring while other agents are active, or against a budget other than sqa-architect's.

### `sqa-reliability-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-reliability-tester.md](../.claude/agents/05-specialist-testing/sqa-reliability-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Behaviour under failure: repeated runs, failing dependencies, retries, restarts; restore of backups, recovery targets, drills
- **Skills:** sqa-hero, sqa-reliability-test, sqa-backup-recovery-test, sqa-cpu-guard, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** Critical flows with their expected stored result; dependencies with documented timeouts and retries; Authorisations in run-context.md: simulated failures, restarts, the restore target; For backups: plan, list of backups, recovery targets, responsible person; Registered test data; issue-ID block
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/reliability-recovery-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-test-planner, sqa-failure-analyst · **Downstream:** sqa-lead, sqa-database-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Alone in its environment while a failure is simulated. Repeated runs may run beside read-only checks.
- **Ask sqa-lead before:** more runs or a longer session than planned. Restarts and restores need the user's authorisation, not sqa-lead's.

### `sqa-responsive-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-responsive-tester.md](../.claude/agents/05-specialist-testing/sqa-responsive-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Current build in the default language across viewports and themes: layout, visibility, overflow, overlap
- **Skills:** sqa-hero, sqa-responsive-test, sqa-theme-test, sqa-ui-test, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The page list (ledger) or discovery; the project's viewports and themes (or the skill defaults, labelled); …; TC IDs, if any
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/responsive-theme-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-exploratory-tester · **Downstream:** sqa-visual-tester, sqa-browser-tester, sqa-accessibility-tester, sqa-language-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst
- **Parallel:** Yes; theme and display changes only on its own accounts.
- **Ask sqa-lead before:** changing the theme or display setting of an account other agents also use.

### `sqa-security-lead`
- **File:** [.claude/agents/05-specialist-testing/sqa-security-lead.md](../.claude/agents/05-specialist-testing/sqa-security-lead.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Lead of the security assessment: threat model, security test plan, authN, authZ (RBAC, ABAC, IDOR/BOLA, BFLA), tenant isolation, session lifecycle, UI error pages in the short checklist, scoring, security section (non-destructive)
- **Skills:** sqa-hero, sqa-threat-model, sqa-permission-test, sqa-login-security-test, sqa-session-security-test, sqa-tenant-isolation-test, sqa-risk-score, sqa-api-test, sqa-screenshot, sqa-root-cause, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The user's authorisation: environment and scope in writing, as recorded in run-context.md (security-test …; run-context.md: base URL, accounts for every role, including two accounts of the same role for IDOR tests; …; Roles and permissions documentation (or the role matrix observed in the UI, marked as observed); the API …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/threat-model-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/security-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-api-tester, sqa-exploratory-tester · **Downstream:** sqa-vulnerability-checker, sqa-web-security, sqa-api-security, sqa-business-security, sqa-mobile-security, sqa-lead, sqa-checker, sqa-report-writer, sqa-api-tester, sqa-integration-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, the user
- **Parallel:** Yes, on its own accounts and data; never alongside tests that change roles or permissions.
- **Ask sqa-lead before:** repeating a confirmed access-control leak on more records (each attempt touches real data). Items outside the authorised scope need the user's authorisation, not sqa-lead's.

### `sqa-visual-tester`
- **File:** [.claude/agents/05-specialist-testing/sqa-visual-tester.md](../.claude/agents/05-specialist-testing/sqa-visual-tester.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Baseline vs current comparison across viewports, themes, directions
- **Skills:** sqa-hero, sqa-visual-test, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** run-context.md: base URL, build, accounts, issue-ID block; The baseline location and build, or approval to create the first baseline; The states in scope: pages × viewports × themes × directions/languages; ignore regions for dynamic content; …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/visual-regression-<taskID>-<YYYYMMDD>.md`, `artifacts/visual-current/`
- **Upstream:** sqa-coordinator, sqa-browser-tester, sqa-responsive-tester · **Downstream:** sqa-browser-tester, sqa-responsive-tester, sqa-language-tester, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, the user
- **Parallel:** Limited: needs a stable build and data on the pages it captures, so not while other agents change them.
- **Ask sqa-lead before:** accepting a new baseline, or ignoring a region in the comparison.

### `sqa-vulnerability-checker`
- **File:** [.claude/agents/05-specialist-testing/sqa-vulnerability-checker.md](../.claude/agents/05-specialist-testing/sqa-vulnerability-checker.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Static and passive review: dependencies, secrets, headers, CORS, cookies, TLS, configuration
- **Skills:** sqa-hero, sqa-dependency-check, sqa-secret-scan, sqa-security-config-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** Read access to the project files, and to the Git history when allowed; For responses: the scope with `passive`, and representative pages; The user's answer about online advisory lookups (`sqa-security-scope §1`); issue-ID block
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/vulnerability-assessment-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-security-lead, sqa-project-analyst · **Downstream:** sqa-lead, sqa-security-lead, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-impact-analyst, the user
- **Parallel:** Yes, read-only.
- **Ask sqa-lead before:** leaving out an ecosystem or a host of the plan. An online lookup that sends project data needs the user, not sqa-lead.

### `sqa-web-security`
- **File:** [.claude/agents/05-specialist-testing/sqa-web-security.md](../.claude/agents/05-specialist-testing/sqa-web-security.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Browser-side probes: injection and XSS, request forgery, redirects, framing, uploads, exposure in the client
- **Skills:** sqa-hero, sqa-web-security-test, sqa-injection-test, sqa-upload-security-test, sqa-data-exposure-test, sqa-root-cause, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking, sqa-test-data-registry
- **Required input:** The authorised scope and the plan rows; `artifacts/security-scope.json`; Base URL, two test accounts of one role and one of the role that reads the values; issue-ID block; Page and action inventory; list of inputs and outputs, when it exists; For server-side request and path checks: the address and the marker file described in sqa-injection-test
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/web-security-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-security-lead, sqa-exploratory-tester · **Downstream:** sqa-lead, sqa-security-lead, sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-tester, the user
- **Parallel:** Yes, on its own accounts and records. Its probe records appear in lists of other agents, so the coordinator announces them.
- **Ask sqa-lead before:** repeating a confirmed weakness on more pages, or leaving out a planned check. Anything outside the scope needs the user, not sqa-lead.

### `sqa-automation-reviewer`
- **File:** [.claude/agents/06-evidence-validation/sqa-automation-reviewer.md](../.claude/agents/06-evidence-validation/sqa-automation-reviewer.md) · **Phase:** Phase 06, Evidence & quality validation
- **Primary responsibility:** Independent review of automation code, in an automation mode only: assertions, locators, waits, data, duplication, error handling, cleanup, dependencies, maintainability
- **Skills:** sqa-hero, sqa-functional-test, sqa-root-cause, sqa-test-data-registry
- **Required input:** The changed files or the suite path in scope (diff, branch or folder), and the runner configuration.; The test cases the scripts implement (TC IDs, expected results).; sqa-architect's automation standards when they exist; otherwise the project's own conventions, stated as such.; Recent run reports and triage reports, when the review is about instability.
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/automation-code-review-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-automation-engineer · **Downstream:** sqa-automation-engineer, sqa-architect, sqa-checker, sqa-lead
- **Parallel:** Yes: read-only.
- **Ask sqa-lead before:** reviewing files outside the brief, or running tests to confirm a finding when they change data.

### `sqa-checker`
- **File:** [.claude/agents/06-evidence-validation/sqa-checker.md](../.claude/agents/06-evidence-validation/sqa-checker.md) · **Phase:** Phase 06, Evidence & quality validation
- **Primary responsibility:** Independent verification of results, evidence statuses and QA output; validation of the agent/skill system
- **Skills:** sqa-hero, sqa-root-cause, sqa-evidence-naming
- **Required input:** run-context.md, the run board, the agents' reports;; copies of the workbooks; `SQA-Evidence/`; the plan and requirements (for the expected results).; `.claude/skills/` and `.claude/agents/`;; a controlled target (base URL + credentials), either with a documented seeded-defect list hidden from the …; a copy of the workbook;; an optional execution budget.
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-checker-verification-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator · **Downstream:** sqa-lead, sqa-manager, the user
- **Parallel:** Yes, after execution. Re-execution of data-changing Fails is sequential.
- **Ask sqa-lead before:** reducing the re-execution sample, or re-executing a data-changing Fail on shared data.

### `sqa-evidence-checker`
- **File:** [.claude/agents/06-evidence-validation/sqa-evidence-checker.md](../.claude/agents/06-evidence-validation/sqa-evidence-checker.md) · **Phase:** Phase 06, Evidence & quality validation
- **Primary responsibility:** Evidence audit (step 9): pass 1 files, relevance, annotation, names, Drive uploads and access, logs; pass 2 Reference links, records, evidence statuses
- **Skills:** sqa-hero, sqa-evidence-naming, sqa-screenshot, sqa-drive-upload, sqa-test-data-registry
- **Required input:** The pass to run (1 or 2); Pass 1: the findings and their claimed evidence (agent reports), the `SQA-Evidence/` folder; Pass 2: the bug register and the workbooks written in the run (read-only copies); Drive access for the metadata and permission checks, and the intended readers from run-context (when uploads …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/evidence-audit-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-retester, sqa-bug-reporter · **Downstream:** sqa-bug-reporter, sqa-checker
- **Parallel:** Yes: pass 1 per finding as findings arrive; pass 2 after sqa-bug-reporter.
- **Ask sqa-lead before:** waiving a check of the audit, e.g. a Drive link that cannot be opened from this session. The screenshot preservation check is never waived.

### `sqa-bug-reporter`
- **File:** [.claude/agents/07-defect-triage/sqa-bug-reporter.md](../.claude/agents/07-defect-triage/sqa-bug-reporter.md) · **Phase:** Phase 07, Defect triage & RCA
- **Primary responsibility:** Issue records (named writer, Issue Evidence Workflow steps 7–8): final dedupe, steps, expected vs actual, severity, Reference links, standard issue output
- **Skills:** sqa-hero, sqa-issue-tracking, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-test-data-registry
- **Required input:** The findings and test-case results in the agents' reports under `artifacts/reports/`. Per issue:; sqa-evidence-checker's pass-1 audit. Only findings with Valid evidence, or evidence justified as impossible, …; The triage report for unclear failures; the retest report and the user's authorisation for status updates.; run-context.md:
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/bug-register.md`
- **Upstream:** sqa-coordinator · **Downstream:** sqa-evidence-checker, sqa-failure-analyst, sqa-lead, sqa-checker, sqa-report-writer
- **Parallel:** No: the single writer of the issue list, one run at a time.
- **Ask sqa-lead before:** changing a finder's proposed severity or priority, or merging findings into one record when their finders disagree.

### `sqa-failure-analyst`
- **File:** [.claude/agents/07-defect-triage/sqa-failure-analyst.md](../.claude/agents/07-defect-triage/sqa-failure-analyst.md) · **Phase:** Phase 07, Defect triage & RCA
- **Primary responsibility:** Classifying failures (the root-cause categories, or Unknown – insufficient evidence) with evidence; owns unexplained and bulk failures and the diagnosis of flaky patterns across runs
- **Skills:** sqa-hero, sqa-root-cause, sqa-issue-tracking, sqa-cpu-guard, sqa-test-data-registry
- **Required input:** The failures handed over: test or step, expected vs actual, the agent's evidence, logs, the run's environment …; run-context.md: base URL, accounts, data reservations; Run history (for flaky patterns), if available
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/triage-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-automation-engineer, sqa-retester · **Downstream:** sqa-automation-engineer, sqa-environment-checker, sqa-test-data-manager, sqa-api-tester, sqa-browser-tester, sqa-test-analyst
- **Parallel:** Yes, per failure; re-runs within the CPU limit.
- **Ask sqa-lead before:** re-running a data-changing test more times than the brief allows, or in another environment.

### `sqa-impact-analyst`
- **File:** [.claude/agents/08-regression-retesting/sqa-impact-analyst.md](../.claude/agents/08-regression-retesting/sqa-impact-analyst.md) · **Phase:** Phase 08, Regression & retesting
- **Primary responsibility:** Change → impacted modules and workflows → targeted regression scope; change impact for the risk scores
- **Skills:** sqa-hero, sqa-regression-test
- **Required input:** The change information: release notes, tickets, fixed IDs, PRs/commits or diff, the build identifiers (before …; Project Context Report (modules, dependencies); the test-case workbook; the regression history in the testing …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/regression-impact-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-retester · **Downstream:** sqa-architect, sqa-test-planner, sqa-lead, sqa-retester, the user
- **Parallel:** Yes, during planning; read-only.
- **Ask sqa-lead before:** recommending a full-suite run, or leaving out a flow that an inferred link marks as possibly affected.

### `sqa-retester`
- **File:** [.claude/agents/08-regression-retesting/sqa-retester.md](../.claude/agents/08-regression-retesting/sqa-retester.md) · **Phase:** Phase 08, Regression & retesting
- **Primary responsibility:** Retesting reported issues, verdicts, sanity and nearby regression around fixes, authorised status updates
- **Skills:** sqa-hero, sqa-regression-test, sqa-issue-tracking, sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-test-data-registry
- **Required input:** The issue list path (and the IDs to retest, if limited); the build to verify; run-context.md: base URL, accounts, data reservations, the named writer, the issue-ID block (for new defects); The user's authorisation for issue-list updates (yes / no)
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/retest-<taskID>-<YYYYMMDD>.md`, `SQA-Evidence/Retesting/<IssueID>/`
- **Upstream:** the user, sqa-coordinator · **Downstream:** sqa-evidence-checker, sqa-bug-reporter, sqa-failure-analyst, sqa-impact-analyst
- **Parallel:** Yes, per issue on reserved data. Status writes go through the named writer.
- **Ask sqa-lead before:** giving a verdict when the original steps can no longer run as written (e.g. the UI changed), or reopening a closed issue.

### `sqa-coverage-checker`
- **File:** [.claude/agents/09-release-readiness/sqa-coverage-checker.md](../.claude/agents/09-release-readiness/sqa-coverage-checker.md) · **Phase:** Phase 09, Final QA audit & release readiness
- **Primary responsibility:** Coverage measurement in every dimension, with denominators; gaps
- **Skills:** sqa-hero, sqa-test-coverage, sqa-page-coverage
- **Required input:** The plan's coverage targets; the page and action ledgers; the traceability matrix; the test-case workbook …; The agents' matrices and reports for the run; the supported browsers, viewports, themes, languages and roles …
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/coverage-audit-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-exploratory-tester, sqa-test-analyst, sqa-checker · **Downstream:** sqa-lead, sqa-architect, sqa-report-writer, sqa-manager
- **Parallel:** After sqa-checker, in the order of the results path (`sqa-agent-coordination §6`); read-only.
- **Ask sqa-lead before:** counting a Blocked or N/A item toward coverage, or using a denominator other than the plan's.

### `sqa-report-writer`
- **File:** [.claude/agents/09-release-readiness/sqa-report-writer.md](../.claude/agents/09-release-readiness/sqa-report-writer.md) · **Phase:** Phase 09, Final QA audit & release readiness
- **Primary responsibility:** Consolidated final report, developer handover (approved by sqa-lead), the run summary for the testing memory (`sqa-testing-modes §6`)
- **Skills:** sqa-hero, sqa-issue-tracking
- **Required input:** see §4 of the agent file
- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`); files: `artifacts/reports/sqa-final-report-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/developer-handover-<taskID>-<YYYYMMDD>.md`
- **Upstream:** sqa-coordinator, sqa-security-lead, sqa-lead, sqa-manager · **Downstream:** sqa-lead, sqa-manager, sqa-bug-reporter
- **Parallel:** No: last, after the coverage audit and sqa-checker.
- **Ask sqa-lead before:** releasing the developer handover, or leaving a finding out of the report.

## 3. Skills

Skill folders stay flat (`.claude/skills/<skill>/SKILL.md`), the only layout Claude Code discovers. Categories follow the STLC and come from `sqa-hero` §5.

| Category | Skill | Purpose | When to invoke | Used by (agents) | Works with (skills it names) | Runs |
|---|---|---|---|---|---|---|
| 00 Orchestration & run control | `sqa-cpu-guard` | The one place for CPU and memory rules: concurrency of agents, browsers and workers | whenever a QA run will start more than one agent, browser instance or Playwright worker, or any heavy test run (full … | sqa-automation-engineer, sqa-browser-tester, sqa-coordinator, sqa-environment-checker, sqa-failure-analyst, sqa-performance-tester, sqa-reliability-tester | — | Run-wide limit, checked before every parallel start |
| 00 Orchestration & run control | `sqa-hero` | Task understanding, routing, planning, parallelism, enforcing the shared rules (`.claude/rules/`), consolidation, final … | FIRST for any QA / SQA task, before any other sqa-* skill | all agents | all skills (it routes to them) | Once per task, first |
| 01–02 Strategy & test design | `sqa-test-strategy` | The testing decision layer: which methods and techniques, why, when and in what order; risk level per feature; method → … | when a new testing task starts (right after sqa-hero, before any execution skill runs) and whenever someone asks which … | sqa-architect, sqa-test-planner | sqa-cpu-guard, sqa-drive-upload, sqa-evidence-naming, sqa-functional-test, sqa-injection-test, sqa-issue-tracking, sqa-regression-test, sqa-root-cause, sqa-screenshot, sqa-test-coverage | Once per task, before execution |
| 03 API & integration | `sqa-api-test` | API contract: endpoint inventory, status codes, schema, validation and error handling | when testing a REST or GraphQL API or the API behind a UI | sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-calculation-tester, sqa-integration-tester, sqa-security-lead | sqa-api-security-test, sqa-contract-test, sqa-data-integrity-test, sqa-drive-upload, sqa-edge-case-test, sqa-evidence-naming, sqa-issue-tracking, sqa-performance-test, sqa-permission-test, sqa-screenshot, sqa-websocket-test | Parallel; write calls on shared data run sequentially |
| 03 API & integration | `sqa-contract-test` | Agreement between provider and consumers: specification, real behaviour, breaking changes between versions, webhooks | when two systems depend on each other and a change on one side could break the other | sqa-api-tester | sqa-api-security-test, sqa-api-test, sqa-data-integrity-test, sqa-regression-test, sqa-test-data-registry, sqa-websocket-test | Parallel; partners only in their sandbox |
| 03 API & integration | `sqa-websocket-test` | Live messages: connection, order, duplicates, reconnect, receivers | when an application updates live | sqa-api-tester | sqa-contract-test, sqa-data-integrity-test, sqa-injection-test, sqa-notification-test, sqa-performance-test, sqa-session-security-test, sqa-tenant-isolation-test, sqa-test-data-registry | Parallel, with two clients |
| 04 Functional & exploratory | `sqa-audit-trail-test` | Who did what and when: complete, right, unchangeable, visible to the right roles | when an application must show later who did what and when | sqa-background-tester | sqa-data-exposure-test, sqa-data-integrity-test, sqa-permission-test, sqa-regression-test, sqa-test-data-registry, sqa-web-security-test | After the actions it checks |
| 04 Functional & exploratory | `sqa-calculation-test` | Independent expected values: totals, tax, discount, commission, rounding, dates, currency | when an application computes numbers or applies business rules | sqa-business-security, sqa-calculation-tester, sqa-test-analyst | sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking, sqa-page-coverage, sqa-screenshot | Parallel, on reserved data |
| 04 Functional & exploratory | `sqa-edge-case-test` | Scenario-level edge cases from business rules: interruptions, repetition, invalid transitions, time | when looking for unusual or overlooked scenarios that existing test cases miss | sqa-edge-case-tester, sqa-test-analyst, sqa-test-data-manager | sqa-business-security-test, sqa-calculation-test, sqa-data-integrity-test, sqa-exploratory-test, sqa-functional-test, sqa-issue-tracking, sqa-reliability-test, sqa-root-cause, sqa-screenshot | Parallel, on reserved data |
| 04 Functional & exploratory | `sqa-exploratory-test` | Charter-based exploration: journeys, tours, unexpected behaviour, missing features | when an application should be explored without (or beyond) predefined test cases | sqa-exploratory-tester | sqa-cpu-guard, sqa-edge-case-test, sqa-issue-tracking, sqa-page-coverage, sqa-root-cause, sqa-screenshot, sqa-test-coverage | Parallel per charter |
| 04 Functional & exploratory | `sqa-file-test` | Imports, exports and generated documents: content, encoding, error lines, repeats | when the application reads or creates files | sqa-background-tester | sqa-calculation-test, sqa-data-integrity-test, sqa-functional-test, sqa-language-test, sqa-notification-test, sqa-test-data-registry, sqa-upload-security-test | Parallel, on reserved data |
| 04 Functional & exploratory | `sqa-functional-test` | Feature behaviour: CRUD flows, validation, search/filter/sort/pagination, per-field EP/BVA, messages | when asked to test a feature, form, module or CRUD flow | sqa-automation-engineer, sqa-automation-reviewer, sqa-edge-case-tester, sqa-test-analyst, sqa-test-data-manager, sqa-tester | sqa-data-integrity-test, sqa-drive-upload, sqa-edge-case-test, sqa-evidence-naming, sqa-issue-tracking, sqa-screenshot | Parallel per module, on reserved data |
| 04 Functional & exploratory | `sqa-notification-test` | Emails, SMS, push and in-app messages: receivers, content, links, time, preferences, duplicates | when the application informs people outside the current page | sqa-background-tester | sqa-calculation-test, sqa-data-exposure-test, sqa-data-integrity-test, sqa-language-test, sqa-login-security-test, sqa-test-data-registry, sqa-websocket-test | Parallel, test receivers only |
| 04 Functional & exploratory | `sqa-page-coverage` | Systematic inventory and execution of every page and action per role; page and action ledgers | when asked for complete or full application testing, to test "every page" or "every button", to map an app, or to prove … | sqa-coverage-checker, sqa-exploratory-tester, sqa-language-tester, sqa-lead, sqa-tester | sqa-calculation-test, sqa-cpu-guard, sqa-drive-upload, sqa-evidence-naming, sqa-exploratory-test, sqa-functional-test, sqa-issue-tracking, sqa-permission-test, sqa-screenshot, sqa-test-coverage | Parallel per role and module |
| 05 Test data & database | `sqa-data-integrity-test` | Data correct everywhere: cross-panel/role sync, UI ↔ API ↔ export, relations, duplicates, concurrency | when data must be proven correct and consistent everywhere it appears | sqa-business-security, sqa-calculation-tester, sqa-database-tester, sqa-integration-tester | sqa-api-test, sqa-calculation-test, sqa-cpu-guard, sqa-data-migration-test, sqa-file-test, sqa-functional-test, sqa-issue-tracking, sqa-notification-test, sqa-performance-test, sqa-permission-test, sqa-root-cause, sqa-screenshot, sqa-websocket-test | Sequenced around the write it checks |
| 05 Test data & database | `sqa-data-migration-test` | Before and after a migration or import: counts, sums, values, relations, repeat, way back | when data moves or changes its structure | sqa-database-tester | sqa-backup-recovery-test, sqa-calculation-test, sqa-data-integrity-test, sqa-regression-test, sqa-test-data-registry | Around the migration its owner runs |
| 05 Test data & database | `sqa-test-data-registry` | The registry of every entity testing creates (`.env.test-data.local`), its statuses, protection after a failure, the … | when testing creates, uses, changes or would clean up test data | sqa-accessibility-tester, sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-automation-reviewer, sqa-background-tester, sqa-browser-tester, sqa-bug-reporter, sqa-business-security, sqa-calculation-tester, sqa-coordinator, sqa-database-tester, sqa-edge-case-tester, sqa-environment-checker, sqa-evidence-checker, sqa-exploratory-tester, sqa-failure-analyst, sqa-integration-tester, sqa-language-tester, sqa-mobile-security, sqa-performance-tester, sqa-reliability-tester, sqa-responsive-tester, sqa-retester, sqa-security-lead, sqa-test-data-manager, sqa-test-planner, sqa-tester, sqa-visual-tester, sqa-vulnerability-checker, sqa-web-security | sqa-data-integrity-test, sqa-evidence-naming, sqa-issue-tracking, sqa-regression-test, sqa-root-cause, sqa-screenshot | Around every test that uses data; parallel writers are safe |
| 06 Accessibility & security | `sqa-accessibility-test` | WCAG: keyboard, focus, names and labels, contrast, ARIA, reflow | when checking whether an application is usable by people with disabilities or keyboard-only users | sqa-accessibility-tester | sqa-functional-test, sqa-issue-tracking, sqa-responsive-test, sqa-screenshot, sqa-theme-test, sqa-ui-test | Parallel |
| 06 Accessibility & security | `sqa-api-security-test` | The OWASP API Security Top 10 2023 map; protected fields, excess data, methods, limits, inventory | when an API needs a security assessment or a coverage map against the OWASP API Security Top 10 | sqa-api-security | sqa-api-test, sqa-business-security-test, sqa-injection-test, sqa-login-security-test, sqa-permission-test, sqa-risk-score, sqa-security-config-test, sqa-session-security-test, sqa-tenant-isolation-test, sqa-test-data-registry, sqa-threat-model, sqa-web-security-test | Parallel, on its own records |
| 06 Accessibility & security | `sqa-business-security-test` | Abuse of valid functions: steps, prices, coupons, payments, duplicates, limits, approvals | when a valid feature could be misused for gain or to skip a rule | sqa-business-security | sqa-calculation-test, sqa-data-integrity-test, sqa-edge-case-test, sqa-permission-test, sqa-risk-score, sqa-test-data-registry, sqa-threat-model | Sequential on shared stock or coupons |
| 06 Accessibility & security | `sqa-data-exposure-test` | Where sensitive data appears without need | when personal, financial, health or secret data could reach someone or some place it should not | sqa-web-security | sqa-api-security-test, sqa-api-test, sqa-notification-test, sqa-permission-test, sqa-risk-score, sqa-secret-scan, sqa-security-config-test, sqa-test-data-registry, sqa-threat-model | Parallel, mostly read-only |
| 06 Accessibility & security | `sqa-dependency-check` | Third-party packages: advisories, age, lock files, integrity | when the third-party packages, plugins, images or build steps of a project have to be checked for known … | sqa-vulnerability-checker | sqa-regression-test, sqa-risk-score, sqa-secret-scan, sqa-security-config-test, sqa-test-strategy | Parallel, read-only |
| 06 Accessibility & security | `sqa-injection-test` | XSS, SQL and NoSQL injection, server-side requests, path traversal, formulas, with harmless probes | when input could be treated as code, a query, a path or an address | sqa-api-security, sqa-web-security | sqa-api-test, sqa-data-exposure-test, sqa-functional-test, sqa-risk-score, sqa-test-data-registry, sqa-threat-model, sqa-upload-security-test | Parallel; its records appear in lists |
| 06 Accessibility & security | `sqa-login-security-test` | Sign-in in depth: password policy, reset, lockout, MFA bypass, enumeration, single sign-on handling | when the security of signing in has to be tested beyond a working login | sqa-security-lead | sqa-notification-test, sqa-permission-test, sqa-risk-score, sqa-session-security-test, sqa-test-data-registry, sqa-threat-model | Parallel, on its own accounts |
| 06 Accessibility & security | `sqa-mobile-security-test` | The app on the device, by OWASP MASVS group | when an Android or iOS app needs a security check | sqa-mobile-security | sqa-api-security-test, sqa-functional-test, sqa-login-security-test, sqa-responsive-test, sqa-risk-score, sqa-secret-scan, sqa-session-security-test, sqa-test-data-registry, sqa-threat-model | One device per run |
| 06 Accessibility & security | `sqa-permission-test` | Login, sessions, roles, permissions, direct URL/API access, IDOR, escalation | when testing login, logout, sessions, user roles or permissions | sqa-security-lead | sqa-api-test, sqa-data-integrity-test, sqa-issue-tracking, sqa-login-security-test, sqa-page-coverage, sqa-risk-score, sqa-screenshot, sqa-session-security-test, sqa-tenant-isolation-test, sqa-threat-model | Parallel on its own accounts; never alongside permission changes |
| 06 Accessibility & security | `sqa-risk-score` | Finding class, CVSS 3.1 with reasoning, severity | when a security finding needs a class, a severity or a CVSS score | sqa-security-lead | sqa-issue-tracking, sqa-test-strategy | After each security finding |
| 06 Accessibility & security | `sqa-secret-scan` | Secrets in files, history and bundles; values are never printed | when passwords, API keys, tokens, private keys or connection strings may have been written into source code, … | sqa-mobile-security, sqa-vulnerability-checker | sqa-data-exposure-test, sqa-dependency-check, sqa-risk-score, sqa-test-data-registry | Parallel, read-only |
| 06 Accessibility & security | `sqa-security-config-test` | Headers, CORS, cookie flags, TLS, debug output, configuration, by reading | when the security settings of a web application or API have to be reviewed | sqa-vulnerability-checker | sqa-data-exposure-test, sqa-dependency-check, sqa-risk-score, sqa-secret-scan, sqa-session-security-test, sqa-threat-model | Parallel, read-only |
| 06 Accessibility & security | `sqa-session-security-test` | Sessions and tokens in depth: JWT validation, expiry, refresh, logout, fixation, concurrent sessions | when sessions and tokens have to be tested in depth | sqa-security-lead | sqa-login-security-test, sqa-permission-test, sqa-risk-score, sqa-security-config-test, sqa-test-data-registry, sqa-threat-model, sqa-web-security-test | Parallel, on its own accounts |
| 06 Accessibility & security | `sqa-tenant-isolation-test` | Data of different customers stays apart on every path | when one application serves several customers, companies, shops, branches or workspaces and their data must stay apart | sqa-security-lead | sqa-data-integrity-test, sqa-file-test, sqa-notification-test, sqa-permission-test, sqa-risk-score, sqa-test-data-registry, sqa-threat-model | Parallel, with two test tenants |
| 06 Accessibility & security | `sqa-threat-model` | Threat model, security test plan, the authorised scope and its gate `security_scope.py` | when a security assessment is being prepared or its scope is being decided | sqa-security-lead | sqa-api-test, sqa-page-coverage, sqa-permission-test, sqa-risk-score, sqa-test-strategy | First in every security assessment |
| 06 Accessibility & security | `sqa-upload-security-test` | Dangerous files: type, name, active content, address, access | when users can upload, import or attach files and the risk of a dangerous file matters | sqa-web-security | sqa-file-test, sqa-injection-test, sqa-permission-test, sqa-risk-score, sqa-security-config-test, sqa-test-data-registry, sqa-threat-model | Parallel, on its own records |
| 06 Accessibility & security | `sqa-web-security-test` | The OWASP Top 10:2025 map; request forgery, redirects, framing, errors, security logging | when a web application needs a security assessment in the browser or a map of what was and was not covered against the … | sqa-web-security | sqa-api-security-test, sqa-audit-trail-test, sqa-business-security-test, sqa-data-exposure-test, sqa-dependency-check, sqa-edge-case-test, sqa-injection-test, sqa-login-security-test, sqa-page-coverage, sqa-permission-test, sqa-risk-score, sqa-secret-scan, sqa-security-config-test, sqa-session-security-test, sqa-tenant-isolation-test, sqa-test-data-registry, sqa-threat-model, sqa-upload-security-test | Parallel, on its own records |
| 07 Cross-browser, responsive & localization | `sqa-browser-test` | Supported-browser compatibility matrix | when an application must work across the browsers it supports | sqa-browser-tester | sqa-cpu-guard, sqa-issue-tracking, sqa-responsive-test, sqa-root-cause, sqa-screenshot, sqa-visual-test | Parallel within the CPU limit |
| 07 Cross-browser, responsive & localization | `sqa-language-test` | Languages, RTL/LTR, translations, switching | when an application supports more than one language or any RTL language | sqa-language-tester | sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking, sqa-screenshot | Parallel, on its own accounts |
| 07 Cross-browser, responsive & localization | `sqa-responsive-test` | Viewport matrix: layout, navigation, tables, modals, touch | when checking layouts across screen sizes | sqa-responsive-tester | sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking, sqa-page-coverage, sqa-screenshot | Parallel |
| 07 Cross-browser, responsive & localization | `sqa-theme-test` | Dark and light themes, per-theme contrast, persistence | when an application offers dark and light (or other) themes | sqa-responsive-tester | sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking, sqa-screenshot | Parallel, on its own accounts |
| 08 Visual & UI | `sqa-ui-test` | Visual consistency, overlap, assets, component states (loading/empty/error) on single screens | when reviewing the visual quality of single screens | sqa-responsive-tester, sqa-tester | sqa-accessibility-test, sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking, sqa-screenshot, sqa-visual-test | Parallel |
| 08 Visual & UI | `sqa-visual-test` | Baseline vs current comparison; baseline management | when the UI must be compared with an earlier version or approved reference | sqa-visual-tester | sqa-browser-test, sqa-cpu-guard, sqa-issue-tracking, sqa-language-test, sqa-responsive-test, sqa-screenshot, sqa-theme-test, sqa-ui-test | Needs stable pages; not alongside changes to them |
| 09 Performance & reliability | `sqa-backup-recovery-test` | A real restore into a separate environment, recovery time and data loss, drills | when it must be shown that data can really be restored | sqa-reliability-tester | sqa-data-integrity-test, sqa-data-migration-test, sqa-reliability-test, sqa-root-cause, sqa-test-data-registry | Alone; never over an environment in use |
| 09 Performance & reliability | `sqa-performance-test` | Page and API timings, Web Vitals, request hygiene, assets, the app's resource growth | when pages or actions are slow, before a release, or when performance testing is requested | sqa-performance-tester | sqa-api-test, sqa-cpu-guard, sqa-issue-tracking, sqa-root-cause, sqa-screenshot | Alone on the machine |
| 09 Performance & reliability | `sqa-reliability-test` | Repeated runs, failing dependencies, retries, timeouts, restarts; no load | when the question is whether an application keeps working over time and through ordinary trouble | sqa-reliability-tester | sqa-backup-recovery-test, sqa-cpu-guard, sqa-data-integrity-test, sqa-edge-case-test, sqa-performance-test, sqa-root-cause, sqa-test-data-registry | Alone in its environment while failures are simulated |
| 10 Evidence & documentation | `sqa-drive-upload` | Drive upload, verification and access; the Reference-cell link rule | when issue screenshots (annotated or combined) must be uploaded to the project's Google Drive folder, when an issue or … | sqa-accessibility-tester, sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-background-tester, sqa-browser-tester, sqa-bug-reporter, sqa-business-security, sqa-calculation-tester, sqa-database-tester, sqa-edge-case-tester, sqa-evidence-checker, sqa-exploratory-tester, sqa-integration-tester, sqa-language-tester, sqa-mobile-security, sqa-performance-tester, sqa-reliability-tester, sqa-responsive-tester, sqa-retester, sqa-security-lead, sqa-tester, sqa-visual-tester, sqa-vulnerability-checker, sqa-web-security | sqa-evidence-naming, sqa-issue-tracking, sqa-screenshot | Parallel, per issue |
| 10 Evidence & documentation | `sqa-evidence-naming` | Evidence filenames and the `SQA-Evidence/` folders (single source of truth) | when naming, renaming, storing or validating any QA screenshot or evidence file (actual, annotated, combined, retest), … | sqa-accessibility-tester, sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-background-tester, sqa-browser-tester, sqa-bug-reporter, sqa-business-security, sqa-calculation-tester, sqa-checker, sqa-database-tester, sqa-edge-case-tester, sqa-evidence-checker, sqa-exploratory-tester, sqa-integration-tester, sqa-language-tester, sqa-mobile-security, sqa-performance-tester, sqa-reliability-tester, sqa-responsive-tester, sqa-retester, sqa-security-lead, sqa-tester, sqa-visual-tester, sqa-vulnerability-checker, sqa-web-security | sqa-drive-upload | Parallel |
| 10 Evidence & documentation | `sqa-screenshot` | Capture, annotate, combine and verify screenshots with nothing blurred, masked or covered (sqa-evidence-integrity §5); … | whenever any agent or skill finds a new confirmed bug, failure or defect, or a retest result needs evidence | sqa-accessibility-tester, sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-background-tester, sqa-browser-tester, sqa-bug-reporter, sqa-business-security, sqa-calculation-tester, sqa-database-tester, sqa-edge-case-tester, sqa-evidence-checker, sqa-exploratory-tester, sqa-integration-tester, sqa-language-tester, sqa-mobile-security, sqa-performance-tester, sqa-reliability-tester, sqa-responsive-tester, sqa-retester, sqa-security-lead, sqa-tester, sqa-visual-tester, sqa-vulnerability-checker, sqa-web-security | sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking | Parallel, per issue |
| 11 Defect management & RCA | `sqa-issue-tracking` | Issue list (workbook, Google Sheet or tracker): duplicate detection, new issues, status updates, the standard issue … | when reading or updating a project's issue list (Excel workbook, Google Sheet or issue tracker) | sqa-accessibility-tester, sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-background-tester, sqa-browser-tester, sqa-bug-reporter, sqa-business-security, sqa-calculation-tester, sqa-coordinator, sqa-database-tester, sqa-edge-case-tester, sqa-exploratory-tester, sqa-failure-analyst, sqa-integration-tester, sqa-language-tester, sqa-mobile-security, sqa-performance-tester, sqa-project-analyst, sqa-reliability-tester, sqa-report-writer, sqa-responsive-tester, sqa-retester, sqa-security-lead, sqa-tester, sqa-visual-tester, sqa-vulnerability-checker, sqa-web-security | sqa-drive-upload, sqa-regression-test, sqa-screenshot, sqa-test-data-registry | Reads in parallel; one writer at a time |
| 11 Defect management & RCA | `sqa-root-cause` | Classifying failures (the root-cause categories, or Unknown – insufficient evidence); confirmed cause vs hypothesis | when a test, check or application behaviour failed and the cause is not yet proven | sqa-api-security, sqa-api-tester, sqa-automation-engineer, sqa-automation-reviewer, sqa-background-tester, sqa-business-security, sqa-checker, sqa-database-tester, sqa-exploratory-tester, sqa-failure-analyst, sqa-integration-tester, sqa-mobile-security, sqa-performance-tester, sqa-reliability-tester, sqa-security-lead, sqa-tester, sqa-vulnerability-checker, sqa-web-security | sqa-browser-test, sqa-cpu-guard, sqa-issue-tracking, sqa-performance-test, sqa-regression-test, sqa-screenshot | Parallel, per failure |
| 12 Regression & retesting | `sqa-regression-test` | Retesting existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify) and impact-based regression | when retesting existing bugs from an issue list ("bug fixed, please verify", "retest the issues"), or for regression … | sqa-automation-engineer, sqa-impact-analyst, sqa-lead, sqa-manager, sqa-retester, sqa-tester | sqa-drive-upload, sqa-evidence-naming, sqa-issue-tracking, sqa-screenshot, sqa-test-data-registry | Retests before regression; regression parallel per module |
| 13 Reporting & quality gates | `sqa-test-coverage` | Coverage measurement across requirements, modules, roles, browsers and viewports; gaps | when someone asks what has and has not been tested | sqa-coverage-checker, sqa-lead, sqa-test-analyst, sqa-test-planner | sqa-edge-case-test, sqa-issue-tracking, sqa-page-coverage, sqa-test-strategy | After execution |

Inputs and outputs of each skill: its *Required inputs* and *Output format* sections (or *Required Inputs and Outputs*, *Output*), in `.claude/skills/<skill>/SKILL.md`.
