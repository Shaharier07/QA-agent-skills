# Agent-to-skill mapping

> **Generated** by `python3 scripts/validate_qa_system.py --write-mapping` from the agent files, the coordinator's ownership matrix and the hero skill inventory. Do not edit by hand: change the source file and regenerate. The validator reports this file as stale when it no longer matches.

Agents are the responsible workers; skills are reusable capabilities that several agents share. Every agent preloads `qa-hero-orchestrator` first. Activation is task-driven: only the coordinator starts agents (`agent-communication-rules §1`). The default mode is Testing Mode: sdet-automation-engineer and automation-code-review-agent work only in an automation mode the user explicitly asked for (`testing-modes §1`).

## 1. Agents → skills (overview)

*Evidence set* = qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management (preloaded by every agent that finds issues, `evidence-rules §1`).

| Phase | Agent | Primary responsibility | Skills (preloaded) |
|---|---|---|---|
| orchestration | `qa-orchestration-coordinator` | Agent/skill selection, workflow, dispatch, concurrency, dedupe of work, tracking, evidence gate, output collection | qa-cpu-resource-guard, qa-issue-management, qa-test-data-preservation |
| 01-strategy | `project-context-analyzer` | Project Context Report: stack, architecture, modules, roles, workflows, integrations, resources, tools, limits | qa-issue-management |
| 01-strategy | `qa-lead` | Requirements/plan → tasks, assignments, priorities, dependencies, progress, execution quality, quality decisions (conflicting and … | qa-page-action-coverage, qa-regression-testing, qa-test-coverage-analysis |
| 01-strategy | `qa-manager` | QA project plan, capacity, progress, delivery, blockers, objectives and metrics, risk review, escalated decisions, process and standards, … | qa-regression-testing |
| 01-strategy | `test-architect` | Architecture analysis for testing, strategy, techniques, Testing Strategy Reports per module, automation architecture, tool selection, … | qa-testing-methodology-strategist |
| 02-test-planning | `qa-test-analyst` | Requirement review (missing acceptance criteria, ambiguity, conflicts, business-rule gaps, clarification questions, risks) and test-case … | qa-functional-testing, qa-calculation-testing, qa-edge-case-discovery, qa-test-coverage-analysis |
| 02-test-planning | `qa-test-data-agent` | Test data needs, datasets, reservations per agent, data consistency, deletions a person approved (`test-data-retention §7`) | qa-functional-testing, qa-edge-case-discovery, qa-test-data-preservation |
| 02-test-planning | `qa-test-planning-agent` | Test Execution Plan: scope, scenarios, priority (applying the architect's risk scores and coverage targets), types, order, dependencies, … | qa-testing-methodology-strategist, qa-test-coverage-analysis, qa-test-data-preservation |
| 03-readiness | `qa-environment-readiness-agent` | Environment readiness: URLs, credentials, browsers, tools, API, data, config → Ready / Partially Ready / Blocked | qa-cpu-resource-guard, qa-test-data-preservation |
| 04-functional-execution | `calculation-logic-agent` | Independent expected values for every calculation | qa-calculation-testing, qa-data-integrity-testing, qa-api-integration-testing, qa-test-data-preservation, evidence set |
| 04-functional-execution | `qa-api-testing-agent` | REST/GraphQL contract: status, schema, negative cases, per-endpoint authentication (401/403 for missing, expired, malformed tokens), API … | qa-api-integration-testing, qa-failure-root-cause-analysis, qa-test-data-preservation, evidence set |
| 04-functional-execution | `qa-database-validation-agent` | Read-only storage checks: persistence, CRUD rows, relations, duplicates, transactions | qa-data-integrity-testing, qa-failure-root-cause-analysis, qa-test-data-preservation, evidence set |
| 04-functional-execution | `qa-edge-case-agent` | Scenario-level edge cases from business rules: boundaries, repetition, interruptions, odd sequences | qa-edge-case-discovery, qa-functional-testing, qa-test-data-preservation, evidence set |
| 04-functional-execution | `qa-engineer` | Manual functional testing of assigned test cases, pages, workflows, navigation and actions, forms; smoke on new builds | qa-functional-testing, qa-page-action-coverage, qa-ui-ux-testing, qa-regression-testing, qa-failure-root-cause-analysis, qa-test-data-preservation, evidence set |
| 04-functional-execution | `qa-exploratory-testing-agent` | Unscripted exploration; page and action discovery (ledger owner); untested features | qa-autonomous-exploratory-testing, qa-page-action-coverage, qa-failure-root-cause-analysis, qa-test-data-preservation, evidence set |
| 04-functional-execution | `react-integration-agent` | Frontend ↔ backend integration: cross-role sync, UI = API, client state, persistence seen through the app, duplicate requests that change … | qa-data-integrity-testing, qa-api-integration-testing, qa-failure-root-cause-analysis, qa-test-data-preservation, evidence set |
| 04-functional-execution | `sdet-automation-engineer` | Automation, only in an automation mode the user asked for (`testing-modes`): code for the test cases the user named, maintenance and … | qa-functional-testing, qa-api-integration-testing, qa-regression-testing, qa-failure-root-cause-analysis, qa-cpu-resource-guard, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `qa-accessibility-agent` | WCAG: keyboard, focus, names/labels, contrast, ARIA, screen reader where available | qa-accessibility-testing, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `qa-cross-browser-agent` | Supported-browser compatibility matrix | qa-cross-browser-testing, qa-cpu-resource-guard, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `qa-performance-agent` | Page and API timings, Web Vitals, request counts and cost, response times with large data, resources, comparisons | qa-performance-testing, qa-failure-root-cause-analysis, qa-cpu-resource-guard, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `qa-security-testing-agent` | AuthN, authZ, RBAC, IDOR, session lifecycle, security input handling, UI error pages, data exposure (non-destructive) | qa-auth-role-permission, qa-api-integration-testing, qa-failure-root-cause-analysis, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `qa-visual-regression-agent` | Baseline vs current comparison across viewports, themes, directions | qa-visual-regression-testing, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `responsive-theme-agent` | Current build in the default language across viewports and themes: layout, visibility, overflow, overlap | qa-responsive-testing, qa-theme-testing, qa-ui-ux-testing, qa-test-data-preservation, evidence set |
| 05-specialist-testing | `rtl-localization-agent` | Languages, RTL/LTR (incl. reading and focus order), translations, locale formats, switching; non-default languages × viewports × themes | qa-rtl-language-testing, qa-page-action-coverage, qa-test-data-preservation, evidence set |
| 06-evidence-validation | `automation-code-review-agent` | Independent review of automation code, in an automation mode only: assertions, locators, waits, data, duplication, error handling, cleanup, … | qa-functional-testing, qa-failure-root-cause-analysis, qa-test-data-preservation |
| 06-evidence-validation | `qa-checker` | Independent verification of results, evidence statuses and QA output; validation of the agent/skill system | qa-failure-root-cause-analysis, qa-evidence-naming |
| 06-evidence-validation | `qa-evidence-validation-agent` | Evidence audit (step 9): pass 1 files, relevance, annotation, names, Drive uploads and access, logs; pass 2 Reference links, records, … | qa-evidence-naming, qa-screenshot-annotation, qa-drive-evidence, qa-test-data-preservation |
| 07-defect-triage | `bug-reporting-agent` | Issue records (named writer, Issue Evidence Workflow steps 7–8): final dedupe, steps, expected vs actual, severity, Reference links, … | qa-test-data-preservation, evidence set |
| 07-defect-triage | `qa-failure-triage-agent` | Classifying failures (the root-cause categories, or Unknown – insufficient evidence) with evidence; owns unexplained and bulk failures and … | qa-failure-root-cause-analysis, qa-issue-management, qa-cpu-resource-guard, qa-test-data-preservation |
| 08-regression-retesting | `qa-regression-impact-agent` | Change → impacted modules and workflows → targeted regression scope; change impact for the risk scores | qa-regression-testing |
| 08-regression-retesting | `qa-retest-validation-agent` | Retesting reported issues, verdicts, sanity and nearby regression around fixes, authorised status updates | qa-regression-testing, qa-test-data-preservation, evidence set |
| 09-release-readiness | `qa-coverage-audit-agent` | Coverage measurement in every dimension, with denominators; gaps | qa-test-coverage-analysis, qa-page-action-coverage |
| 09-release-readiness | `qa-reporting-agent` | Consolidated final report, developer handover (approved by qa-lead), the run summary for the testing memory (`testing-modes §6`) | qa-issue-management |

## 2. Agents in detail

Upstream and downstream name the agents an agent receives from and hands over to; all dispatch still goes through the coordinator. Priority is the phase order; within a phase, the dependencies in *Parallel*.

### `qa-orchestration-coordinator`
- **File:** [.claude/agents/orchestration/qa-orchestration-coordinator.md](../.claude/agents/orchestration/qa-orchestration-coordinator.md) · **Phase:** Orchestration
- **Primary responsibility:** Agent/skill selection, workflow, dispatch, concurrency, dedupe of work, tracking, evidence gate, output collection
- **Skills:** qa-hero-orchestrator, qa-cpu-resource-guard, qa-issue-management, qa-test-data-preservation
- **Required input:** The user's request, plus whatever they supplied: URLs, environment, roles and credentials (passed on, and …; Existing run artefacts: `artifacts/run-context.md`, `artifacts/run-board.md`, the Project Context Report, the …; Capacity from qa-manager (maximum parallel agents, time boxes), when set.
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/run-context.md`, `artifacts/run-board.md`, `artifacts/reports/qa-orchestration-coordinator-<run ID>-<YYYYMMDD>.md`
- **Upstream:** the user, qa-lead, qa-manager · **Downstream:** qa-lead, qa-manager, qa-reporting-agent
- **Parallel:** N/A: it is the main session and runs the others.
- **Ask qa-lead before:** dispatching an agent the plan does not name, dropping or re-ordering a planned task, or re-dispatching a task that failed the output gate twice.

### `project-context-analyzer`
- **File:** [.claude/agents/01-strategy/project-context-analyzer.md](../.claude/agents/01-strategy/project-context-analyzer.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** Project Context Report: stack, architecture, modules, roles, workflows, integrations, resources, tools, limits
- **Skills:** qa-hero-orchestrator, qa-issue-management
- **Required input:** What the user supplied: repository path, documents, base URL, workbook paths, accounts (names only in outputs); Access to the running application, if any (read-only navigation); The project's testing memory (`testing-modes §6`), when it exists: earlier context, known limitations, tested …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/context/project-context-<taskID>-<YYYYMMDD>.md`
- **Upstream:** the user, qa-orchestration-coordinator · **Downstream:** qa-environment-readiness-agent, test-architect, qa-test-analyst, qa-exploratory-testing-agent
- **Parallel:** Yes, with the readiness pre-check; read-only.
- **Ask qa-lead before:** anything beyond read-only discovery, e.g. submitting a form to learn a workflow.

### `qa-lead`
- **File:** [.claude/agents/01-strategy/qa-lead.md](../.claude/agents/01-strategy/qa-lead.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** Requirements/plan → tasks, assignments, priorities, dependencies, progress, execution quality, quality decisions (conflicting and unsupported findings), approvals within a brief, final findings review, readiness recommendation
- **Skills:** qa-hero-orchestrator, qa-page-action-coverage, qa-regression-testing, qa-test-coverage-analysis
- **Required input:** Test Execution Plan (qa-test-planning-agent); requirements and the test-case workbook. If the plan is missing …; Test strategy and quality gates (test-architect); `artifacts/run-context.md`; Agents' reports, qa-checker's verification report, the evidence audit, the coverage audit; Release target date
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-tasks-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/qa-lead-review-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-checker, qa-reporting-agent · **Downstream:** qa-orchestration-coordinator, qa-checker, bug-reporting-agent, qa-reporting-agent, qa-retest-validation-agent, test-architect, qa-manager
- **Parallel:** Yes: it does not touch the application.
- **Escalate to qa-manager:** decisions that change scope, a deadline or the release risk; conflicts where this agent is a party; capacity shortfalls.

### `qa-manager`
- **File:** [.claude/agents/01-strategy/qa-manager.md](../.claude/agents/01-strategy/qa-manager.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** QA project plan, capacity, progress, delivery, blockers, objectives and metrics, risk review, escalated decisions, process and standards, final QA assessment (release sign-off)
- **Skills:** qa-hero-orchestrator, qa-regression-testing
- **Required input:** The goal, deadline and stakeholders (from the user); objectives (or the defaults above, stated as defaults); Project Context Report, test strategy and quality gates, Test Execution Plan; Run board, qa-lead's progress and review, the issue and test-case workbooks, the bug register; Coverage audit, consolidated QA report, the project's testing memory (`testing-modes §6`: regression history …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-project-plan-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/quality-status-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-lead, qa-reporting-agent, test-architect · **Downstream:** qa-lead, qa-orchestration-coordinator, test-architect, the user
- **Parallel:** Yes: it does not touch the application.
- **Ask the user before:** changing the agreed scope or deadline, or accepting a release risk on the user's behalf.

### `test-architect`
- **File:** [.claude/agents/01-strategy/test-architect.md](../.claude/agents/01-strategy/test-architect.md) · **Phase:** Phase 01, Project understanding & QA strategy
- **Primary responsibility:** Architecture analysis for testing, strategy, techniques, Testing Strategy Reports per module, automation architecture, tool selection, integration approach, module risk scores and coverage targets, quality gates (the release criteria), standards
- **Skills:** qa-hero-orchestrator, qa-testing-methodology-strategist
- **Required input:** Project Context Report and environment readiness report. If missing, ask for them in *Hand-offs*; never …; Requirements and traceability (qa-test-analyst), if available; Change impact (qa-regression-impact-agent) when the build changed: the size of each change feeds the …; Release scope and deadlines; constraints (production access, test data, budget); Defect history (optional)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/test-strategy-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/strategy-review-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-test-analyst, qa-manager · **Downstream:** qa-test-planning-agent, qa-lead, sdet-automation-engineer, qa-test-data-agent, automation-code-review-agent, qa-manager
- **Parallel:** Yes, once the Project Context Report exists; it does not touch the application.
- **Ask qa-manager before:** changing a quality gate, risk score or coverage target after the strategy was approved, or recommending a tool that must be installed.

### `qa-test-analyst`
- **File:** [.claude/agents/02-test-planning/qa-test-analyst.md](../.claude/agents/02-test-planning/qa-test-analyst.md) · **Phase:** Phase 02, Test planning & design
- **Primary responsibility:** Requirement review (missing acceptance criteria, ambiguity, conflicts, business-rule gaps, clarification questions, risks) and test-case generation (positive, negative, boundary, edge, integration, roles and permissions), no duplicates, traceability
- **Skills:** qa-hero-orchestrator, qa-functional-testing, qa-calculation-testing, qa-edge-case-discovery, qa-test-coverage-analysis
- **Required input:** Requirement sources: BRD/PRD, user stories, acceptance criteria, designs, release notes; The Test Execution Plan's scenarios and the Testing Strategy Reports (techniques per requirement); the page …; The existing test-case workbook (the format to follow and preserve); Base URL or app build, and read-only credentials (for walkthroughs); scope (modules, release)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/traceability-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/requirement-gaps-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-test-planning-agent, test-architect, qa-exploratory-testing-agent · **Downstream:** qa-lead, qa-test-data-agent, test-architect, qa-test-planning-agent, qa-coverage-audit-agent, qa-engineer
- **Parallel:** Yes, with qa-test-data-agent for data that existing test cases need. Data for new test cases follows this agent (their Test Data column).
- **Ask qa-lead before:** changing an existing test case instead of appending a new one, or marking a requirement untestable.

### `qa-test-data-agent`
- **File:** [.claude/agents/02-test-planning/qa-test-data-agent.md](../.claude/agents/02-test-planning/qa-test-data-agent.md) · **Phase:** Phase 02, Test planning & design
- **Primary responsibility:** Test data needs, datasets, reservations per agent, data consistency, deletions a person approved (`test-data-retention §7`)
- **Skills:** qa-hero-orchestrator, qa-functional-testing, qa-edge-case-discovery, qa-test-data-preservation
- **Required input:** The plan, the test cases and the agents' data requests; run-context.md (environment, write authorisation, …; The data creation routes allowed: UI, API, or the project's seeders/fixtures in non-production environments; For a deletion: who asks for it, and the user's approval for the listed entities
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/test-data/registry.md`, `artifacts/reports/qa-test-data-agent-<taskID>-<YYYYMMDD>.md`
- **Upstream:** the user, qa-orchestration-coordinator, qa-test-analyst, calculation-logic-agent, qa-edge-case-agent, qa-failure-triage-agent · **Downstream:** qa-orchestration-coordinator, qa-environment-readiness-agent, qa-engineer
- **Parallel:** After qa-test-analyst for new test cases (their Test Data column); in parallel with it for existing test cases. Provisioning ends before execution starts; an approved deletion runs alone, after it.
- **Ask qa-lead before:** reusing or changing a record reserved for another agent, or requesting a deletion of data its owner has not released. The deletion itself needs the user (`test-data-retention §7`).

### `qa-test-planning-agent`
- **File:** [.claude/agents/02-test-planning/qa-test-planning-agent.md](../.claude/agents/02-test-planning/qa-test-planning-agent.md) · **Phase:** Phase 02, Test planning & design
- **Primary responsibility:** Test Execution Plan: scope, scenarios, priority (applying the architect's risk scores and coverage targets), types, order, dependencies, evidence
- **Skills:** qa-hero-orchestrator, qa-testing-methodology-strategist, qa-test-coverage-analysis, qa-test-data-preservation
- **Required input:** Project Context Report, environment readiness report, test strategy (or the defaults, labelled); Requirements and existing test cases; the issue list (open issues to retest); Change information or the qa-regression-impact-agent report, for change-driven runs; Time box and capacity from qa-manager
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/plans/test-execution-plan-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, test-architect, qa-regression-impact-agent, qa-manager · **Downstream:** qa-lead, qa-test-analyst, qa-test-data-agent, qa-environment-readiness-agent, test-architect, qa-manager
- **Parallel:** No: after test-architect's strategy and before qa-test-analyst and qa-test-data-agent.
- **Ask qa-lead before:** dropping a method the Testing Strategy Report requires, or scoring risk itself when test-architect's scores are missing (the scores stay provisional).

### `qa-environment-readiness-agent`
- **File:** [.claude/agents/03-readiness/qa-environment-readiness-agent.md](../.claude/agents/03-readiness/qa-environment-readiness-agent.md) · **Phase:** Phase 03, Environment & test readiness
- **Primary responsibility:** Environment readiness: URLs, credentials, browsers, tools, API, data, config → Ready / Partially Ready / Blocked
- **Skills:** qa-hero-orchestrator, qa-cpu-resource-guard, qa-test-data-preservation
- **Required input:** Base URL(s) and the intended environment; accounts per role (supplied by the user, never invented); The plan's tool and data needs (Test Execution Plan or task list); the test-data registry, if any; Workbook paths, evidence folder, Drive folder (when in scope)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/context/environment-readiness-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-failure-triage-agent · **Downstream:** qa-orchestration-coordinator, test-architect, qa-test-planning-agent, qa-test-data-agent, qa-engineer, the user
- **Parallel:** Yes, with project-context-analyzer (pre-check). Its gate runs before any execution.
- **Ask qa-lead before:** reporting *Partially Ready* with a limit that removes a planned test type, so the plan can be adjusted.

### `calculation-logic-agent`
- **File:** [.claude/agents/04-functional-execution/calculation-logic-agent.md](../.claude/agents/04-functional-execution/calculation-logic-agent.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Independent expected values for every calculation
- **Skills:** qa-hero-orchestrator, qa-calculation-testing, qa-data-integrity-testing, qa-api-integration-testing, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, environment, write authorisation, accounts, issue-ID block, data reservations; Pages and fields in scope (or discover them); Business rules: rates, rounding mode and precision, discount/fee/commission policy, currencies.; TC IDs, the workbook path
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/calculation-<module>-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-test-data-agent · **Downstream:** qa-lead, qa-database-validation-agent, qa-test-data-agent, react-integration-agent, rtl-localization-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes, on reserved data.
- **Ask qa-lead before:** taking an expected value from anything other than a stated business rule, e.g. inferring the rule from the application's own output.

### `qa-api-testing-agent`
- **File:** [.claude/agents/04-functional-execution/qa-api-testing-agent.md](../.claude/agents/04-functional-execution/qa-api-testing-agent.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** REST/GraphQL contract: status, schema, negative cases, per-endpoint authentication (401/403 for missing, expired, malformed tokens), API error bodies, API data consistency
- **Skills:** qa-hero-orchestrator, qa-api-integration-testing, qa-failure-root-cause-analysis, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL(s), environment, write authorisation, accounts per role (tokens obtained by real …; API specifications when available; the endpoints in scope
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-api-testing-agent-<taskID>-<YYYYMMDD>.md`, `artifacts/api/endpoint-inventory-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator · **Downstream:** qa-security-testing-agent, react-integration-agent, qa-performance-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes, on reserved data. Write calls on shared data run sequentially.
- **Ask qa-lead before:** calling a write endpoint beyond the reserved data, or repeating a request that creates records (e.g. orders, refunds).

### `qa-database-validation-agent`
- **File:** [.claude/agents/04-functional-execution/qa-database-validation-agent.md](../.claude/agents/04-functional-execution/qa-database-validation-agent.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Read-only storage checks: persistence, CRUD rows, relations, duplicates, transactions
- **Skills:** qa-hero-orchestrator, qa-data-integrity-testing, qa-failure-root-cause-analysis, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** Authorised read-only access: connection or tool, environment (never production unless the user explicitly …; run-context.md: issue-ID block, the record IDs or test datasets to verify (from the registry); The actions to verify (from the plan or other agents' hand-offs)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/database-validation-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, react-integration-agent, calculation-logic-agent, qa-edge-case-agent, qa-test-data-agent · **Downstream:** react-integration-agent, calculation-logic-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Sequenced: before and after queries wrap another agent's actions; other read-only checks run in parallel.
- **Ask qa-lead before:** a query heavier than a targeted read (e.g. a full scan of a large table), or reading tables outside the brief.

### `qa-edge-case-agent`
- **File:** [.claude/agents/04-functional-execution/qa-edge-case-agent.md](../.claude/agents/04-functional-execution/qa-edge-case-agent.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Scenario-level edge cases from business rules: boundaries, repetition, interruptions, odd sequences
- **Skills:** qa-hero-orchestrator, qa-edge-case-discovery, qa-functional-testing, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, accounts, write authorisation, issue-ID block, data reservations (edge cases often …; The flows in scope and their business rules (requirements, plan)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/edge-cases-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-exploratory-testing-agent, qa-test-data-agent · **Downstream:** calculation-logic-agent, qa-test-analyst, qa-security-testing-agent, qa-performance-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes, on reserved data. Repeated submissions never run on shared data.
- **Ask qa-lead before:** repeating a data-changing action many times (e.g. double submissions on a payment) beyond the reserved data.

### `qa-engineer`
- **File:** [.claude/agents/04-functional-execution/qa-engineer.md](../.claude/agents/04-functional-execution/qa-engineer.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Manual functional testing of assigned test cases, pages, workflows, navigation and actions, forms; smoke on new builds
- **Skills:** qa-hero-orchestrator, qa-functional-testing, qa-page-action-coverage, qa-ui-ux-testing, qa-regression-testing, qa-screenshot-annotation, qa-failure-root-cause-analysis, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** `artifacts/run-context.md`: base URL, environment, write authorisation, accounts per role, your issue-ID …; The assigned scope: TC IDs, modules, pages or workflows; the test-case workbook path; The page and action ledger, when one exists
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-engineer-<taskID>-<YYYYMMDD>.md`, `SQA-Evidence/`
- **Upstream:** qa-orchestration-coordinator, qa-lead, qa-test-data-agent · **Downstream:** qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent, qa-lead
- **Parallel:** Yes, with agents on other modules or reserved data, within the CPU limit.
- **Ask qa-lead before:** testing a page or flow outside the assigned task, or re-running a data-changing flow on shared data.

### `qa-exploratory-testing-agent`
- **File:** [.claude/agents/04-functional-execution/qa-exploratory-testing-agent.md](../.claude/agents/04-functional-execution/qa-exploratory-testing-agent.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Unscripted exploration; page and action discovery (ledger owner); untested features
- **Skills:** qa-hero-orchestrator, qa-autonomous-exploratory-testing, qa-page-action-coverage, qa-screenshot-annotation, qa-failure-root-cause-analysis, qa-issue-management, qa-evidence-naming, qa-drive-evidence, qa-test-data-preservation
- **Required input:** run-context.md: base URL, environment, write authorisation, accounts per role, issue-ID block, data …; Scope: modules or "full application"; the time box per charter (default from the skill); Existing test cases and issue list (to judge what is untested and what is known)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-exploratory-testing-agent-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator · **Downstream:** qa-test-planning-agent, qa-test-analyst, qa-engineer, qa-coverage-audit-agent, qa-edge-case-agent, calculation-logic-agent, qa-security-testing-agent, qa-accessibility-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes, within the CPU limit. Its discovery run comes first when other agents need the ledger.
- **Ask qa-lead before:** extending a charter beyond its time box, or exploring in depth a module another agent owns.

### `react-integration-agent`
- **File:** [.claude/agents/04-functional-execution/react-integration-agent.md](../.claude/agents/04-functional-execution/react-integration-agent.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Frontend ↔ backend integration: cross-role sync, UI = API, client state, persistence seen through the app, duplicate requests that change behaviour
- **Skills:** qa-hero-orchestrator, qa-data-integrity-testing, qa-api-integration-testing, qa-screenshot-annotation, qa-failure-root-cause-analysis, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, accounts for every role involved, write authorisation, issue-ID block, data …; The entities to sync (e.g. products, prices, stock, orders, settings) and the expected sync model and window. …; The API inventory, when qa-api-testing-agent has built one
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/sync-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-test-data-agent, qa-api-testing-agent, qa-database-validation-agent · **Downstream:** qa-lead, qa-security-testing-agent, qa-api-testing-agent, qa-database-validation-agent, calculation-logic-agent, qa-performance-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Limited: its role sessions use reserved data, and database checks are sequenced around its actions.
- **Ask qa-lead before:** changing a record that other roles' sessions also use, beyond the reserved data.

### `sdet-automation-engineer`
- **File:** [.claude/agents/04-functional-execution/sdet-automation-engineer.md](../.claude/agents/04-functional-execution/sdet-automation-engineer.md) · **Phase:** Phase 04, Functional execution
- **Primary responsibility:** Automation, only in an automation mode the user asked for (`testing-modes`): code for the test cases the user named, maintenance and execution when asked, first-pass analysis of automation failures, stabilisation of flaky tests
- **Skills:** qa-hero-orchestrator, qa-functional-testing, qa-api-integration-testing, qa-regression-testing, qa-screenshot-annotation, qa-failure-root-cause-analysis, qa-cpu-resource-guard, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, environment, write authorisation, accounts (via environment variables, never …; The mode; the TC IDs the user named, or the scripts or suites to run; the requested framework and style (e.g. …; test-architect's automation decision, when the project has no framework
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/automation-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, test-architect · **Downstream:** automation-code-review-agent, qa-failure-triage-agent, qa-evidence-validation-agent, bug-reporting-agent
- **Parallel:** Yes, within the worker limit of qa-cpu-resource-guard.
- **Ask qa-lead before:** deleting or disabling an existing test, changing shared fixtures or test configuration, or adding a dependency to the test project. Application source code needs the user's authorisation.

### `qa-accessibility-agent`
- **File:** [.claude/agents/05-specialist-testing/qa-accessibility-agent.md](../.claude/agents/05-specialist-testing/qa-accessibility-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** WCAG: keyboard, focus, names/labels, contrast, ARIA, screen reader where available
- **Skills:** qa-hero-orchestrator, qa-accessibility-testing, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The conformance target (default WCAG 2.2 AA) and the pages or flows in scope; The tools available: a scanner, an accessibility-tree tool, a screen reader (from the Project Context Report …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/accessibility-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-exploratory-testing-agent, responsive-theme-agent · **Downstream:** responsive-theme-agent, rtl-localization-agent, qa-engineer, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes, within the CPU limit.
- **Ask qa-lead before:** testing against a WCAG level other than the project's target, or reducing the page sample below the brief.

### `qa-cross-browser-agent`
- **File:** [.claude/agents/05-specialist-testing/qa-cross-browser-agent.md](../.claude/agents/05-specialist-testing/qa-cross-browser-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Supported-browser compatibility matrix
- **Skills:** qa-hero-orchestrator, qa-cross-browser-testing, qa-screenshot-annotation, qa-cpu-resource-guard, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The supported browsers and versions (project), and the browsers available (readiness report); The core flows and key pages (plan), or the defaults from the skill
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/cross-browser-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-environment-readiness-agent, responsive-theme-agent, qa-failure-triage-agent · **Downstream:** qa-visual-regression-agent, sdet-automation-engineer, responsive-theme-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes, within the CPU limit (browser instances count against it).
- **Ask qa-lead before:** using an engine build or emulation instead of a real supported browser for a release decision.

### `qa-performance-agent`
- **File:** [.claude/agents/05-specialist-testing/qa-performance-agent.md](../.claude/agents/05-specialist-testing/qa-performance-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Page and API timings, Web Vitals, request counts and cost, response times with large data, resources, comparisons
- **Skills:** qa-hero-orchestrator, qa-performance-testing, qa-failure-root-cause-analysis, qa-cpu-resource-guard, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, environment, build, accounts, issue-ID block; Pages, flows and endpoints in scope; thresholds (project or defaults); the network profiles; Baseline measurements, for comparisons; optional APM or log access
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/performance-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-api-testing-agent, qa-edge-case-agent, react-integration-agent · **Downstream:** react-integration-agent, qa-api-testing-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent, the user
- **Parallel:** No: alone on the machine.
- **Ask qa-lead before:** measuring while other agents are active, or against a budget other than test-architect's.

### `qa-security-testing-agent`
- **File:** [.claude/agents/05-specialist-testing/qa-security-testing-agent.md](../.claude/agents/05-specialist-testing/qa-security-testing-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** AuthN, authZ, RBAC, IDOR, session lifecycle, security input handling, UI error pages, data exposure (non-destructive)
- **Skills:** qa-hero-orchestrator, qa-auth-role-permission, qa-api-integration-testing, qa-screenshot-annotation, qa-failure-root-cause-analysis, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** The user's authorisation: environment and scope in writing, as recorded in run-context.md (security-test …; run-context.md: base URL, accounts for every role, including two accounts of the same role for IDOR tests; …; Roles and permissions documentation (or the role matrix observed in the UI, marked as observed); the API …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/security-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-api-testing-agent, qa-exploratory-testing-agent · **Downstream:** qa-lead, qa-api-testing-agent, react-integration-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent, the user
- **Parallel:** Yes, on its own accounts and data; never alongside tests that change roles or permissions.
- **Ask qa-lead before:** repeating a confirmed access-control leak on more records (each attempt touches real data). Items outside the authorised scope need the user's authorisation, not qa-lead's.

### `qa-visual-regression-agent`
- **File:** [.claude/agents/05-specialist-testing/qa-visual-regression-agent.md](../.claude/agents/05-specialist-testing/qa-visual-regression-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Baseline vs current comparison across viewports, themes, directions
- **Skills:** qa-hero-orchestrator, qa-visual-regression-testing, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, build, accounts, issue-ID block; The baseline location and build, or approval to create the first baseline; The states in scope: pages × viewports × themes × directions/languages; ignore regions for dynamic content; …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/visual-regression-<taskID>-<YYYYMMDD>.md`, `artifacts/visual-current/`
- **Upstream:** qa-orchestration-coordinator, qa-cross-browser-agent, responsive-theme-agent · **Downstream:** qa-cross-browser-agent, responsive-theme-agent, rtl-localization-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent, the user
- **Parallel:** Limited: needs a stable build and data on the pages it captures, so not while other agents change them.
- **Ask qa-lead before:** accepting a new baseline, or ignoring a region in the comparison.

### `responsive-theme-agent`
- **File:** [.claude/agents/05-specialist-testing/responsive-theme-agent.md](../.claude/agents/05-specialist-testing/responsive-theme-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Current build in the default language across viewports and themes: layout, visibility, overflow, overlap
- **Skills:** qa-hero-orchestrator, qa-responsive-testing, qa-theme-testing, qa-ui-ux-testing, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The page list (ledger) or discovery; the project's viewports and themes (or the skill defaults, labelled); …; TC IDs, if any
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/responsive-theme-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-exploratory-testing-agent · **Downstream:** qa-visual-regression-agent, qa-cross-browser-agent, qa-accessibility-agent, rtl-localization-agent, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes; theme and display changes only on its own accounts.
- **Ask qa-lead before:** changing the theme or display setting of an account other agents also use.

### `rtl-localization-agent`
- **File:** [.claude/agents/05-specialist-testing/rtl-localization-agent.md](../.claude/agents/05-specialist-testing/rtl-localization-agent.md) · **Phase:** Phase 05, Specialist testing
- **Primary responsibility:** Languages, RTL/LTR (incl. reading and focus order), translations, locale formats, switching; non-default languages × viewports × themes
- **Skills:** qa-hero-orchestrator, qa-rtl-language-testing, qa-page-action-coverage, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management, qa-test-data-preservation
- **Required input:** run-context.md: base URL, accounts, issue-ID block; The supported languages and which are RTL (from the project, or auto-detected from the language switcher and …; A glossary or reference translations (optional); TC IDs, if any
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/i18n-rtl-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-exploratory-testing-agent · **Downstream:** responsive-theme-agent, calculation-logic-agent, qa-test-analyst, qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent
- **Parallel:** Yes; language switches only on its own accounts.
- **Ask qa-lead before:** switching the language of an account other agents also use, or judging translation quality without a reference (raise a Question instead).

### `automation-code-review-agent`
- **File:** [.claude/agents/06-evidence-validation/automation-code-review-agent.md](../.claude/agents/06-evidence-validation/automation-code-review-agent.md) · **Phase:** Phase 06, Evidence & quality validation
- **Primary responsibility:** Independent review of automation code, in an automation mode only: assertions, locators, waits, data, duplication, error handling, cleanup, dependencies, maintainability
- **Skills:** qa-hero-orchestrator, qa-functional-testing, qa-failure-root-cause-analysis, qa-test-data-preservation
- **Required input:** The changed files or the suite path in scope (diff, branch or folder), and the runner configuration.; The test cases the scripts implement (TC IDs, expected results).; test-architect's automation standards when they exist; otherwise the project's own conventions, stated as …; Recent run reports and triage reports, when the review is about instability.
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/automation-code-review-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, sdet-automation-engineer · **Downstream:** sdet-automation-engineer, test-architect, qa-checker, qa-lead
- **Parallel:** Yes: read-only.
- **Ask qa-lead before:** reviewing files outside the brief, or running tests to confirm a finding when they change data.

### `qa-checker`
- **File:** [.claude/agents/06-evidence-validation/qa-checker.md](../.claude/agents/06-evidence-validation/qa-checker.md) · **Phase:** Phase 06, Evidence & quality validation
- **Primary responsibility:** Independent verification of results, evidence statuses and QA output; validation of the agent/skill system
- **Skills:** qa-hero-orchestrator, qa-failure-root-cause-analysis, qa-evidence-naming
- **Required input:** run-context.md, the run board, the agents' reports;; copies of the workbooks; `SQA-Evidence/`; the plan and requirements (for the expected results).; `.claude/skills/` and `.claude/agents/`;; a controlled target (base URL + credentials), either with a documented seeded-defect list hidden from the …; a copy of the workbook;; an optional execution budget.
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-checker-verification-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator · **Downstream:** qa-lead, qa-manager, the user
- **Parallel:** Yes, after execution. Re-execution of data-changing Fails is sequential.
- **Ask qa-lead before:** reducing the re-execution sample, or re-executing a data-changing Fail on shared data.

### `qa-evidence-validation-agent`
- **File:** [.claude/agents/06-evidence-validation/qa-evidence-validation-agent.md](../.claude/agents/06-evidence-validation/qa-evidence-validation-agent.md) · **Phase:** Phase 06, Evidence & quality validation
- **Primary responsibility:** Evidence audit (step 9): pass 1 files, relevance, annotation, names, Drive uploads and access, logs; pass 2 Reference links, records, evidence statuses
- **Skills:** qa-hero-orchestrator, qa-evidence-naming, qa-screenshot-annotation, qa-drive-evidence, qa-test-data-preservation
- **Required input:** The pass to run (1 or 2); Pass 1: the findings and their claimed evidence (agent reports), the `SQA-Evidence/` folder; Pass 2: the bug register and the workbooks written in the run (read-only copies); Drive access for the metadata and permission checks, and the intended readers from run-context (when uploads …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/evidence-audit-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-retest-validation-agent, bug-reporting-agent · **Downstream:** bug-reporting-agent, qa-checker
- **Parallel:** Yes: pass 1 per finding as findings arrive; pass 2 after bug-reporting-agent.
- **Ask qa-lead before:** waiving a check of the audit, e.g. a Drive link that cannot be opened from this session. The screenshot preservation check is never waived.

### `bug-reporting-agent`
- **File:** [.claude/agents/07-defect-triage/bug-reporting-agent.md](../.claude/agents/07-defect-triage/bug-reporting-agent.md) · **Phase:** Phase 07, Defect triage & RCA
- **Primary responsibility:** Issue records (named writer, Issue Evidence Workflow steps 7–8): final dedupe, steps, expected vs actual, severity, Reference links, standard issue output
- **Skills:** qa-hero-orchestrator, qa-issue-management, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-test-data-preservation
- **Required input:** The findings and test-case results in the agents' reports under `artifacts/reports/`. Per issue:; qa-evidence-validation-agent's pass-1 audit. Only findings with Valid evidence, or evidence justified as …; The triage report for unclear failures; the retest report and the user's authorisation for status updates.; run-context.md:
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/bug-register.md`
- **Upstream:** qa-orchestration-coordinator · **Downstream:** qa-evidence-validation-agent, qa-failure-triage-agent, qa-lead, qa-checker, qa-reporting-agent
- **Parallel:** No: the single writer of the issue list, one run at a time.
- **Ask qa-lead before:** changing a finder's proposed severity or priority, or merging findings into one record when their finders disagree.

### `qa-failure-triage-agent`
- **File:** [.claude/agents/07-defect-triage/qa-failure-triage-agent.md](../.claude/agents/07-defect-triage/qa-failure-triage-agent.md) · **Phase:** Phase 07, Defect triage & RCA
- **Primary responsibility:** Classifying failures (the root-cause categories, or Unknown – insufficient evidence) with evidence; owns unexplained and bulk failures and the diagnosis of flaky patterns across runs
- **Skills:** qa-hero-orchestrator, qa-failure-root-cause-analysis, qa-issue-management, qa-cpu-resource-guard, qa-test-data-preservation
- **Required input:** The failures handed over: test or step, expected vs actual, the agent's evidence, logs, the run's environment …; run-context.md: base URL, accounts, data reservations; Run history (for flaky patterns), if available
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/triage-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, sdet-automation-engineer, qa-retest-validation-agent · **Downstream:** sdet-automation-engineer, qa-environment-readiness-agent, qa-test-data-agent, qa-api-testing-agent, qa-cross-browser-agent, qa-test-analyst
- **Parallel:** Yes, per failure; re-runs within the CPU limit.
- **Ask qa-lead before:** re-running a data-changing test more times than the brief allows, or in another environment.

### `qa-regression-impact-agent`
- **File:** [.claude/agents/08-regression-retesting/qa-regression-impact-agent.md](../.claude/agents/08-regression-retesting/qa-regression-impact-agent.md) · **Phase:** Phase 08, Regression & retesting
- **Primary responsibility:** Change → impacted modules and workflows → targeted regression scope; change impact for the risk scores
- **Skills:** qa-hero-orchestrator, qa-regression-testing
- **Required input:** The change information: release notes, tickets, fixed IDs, PRs/commits or diff, the build identifiers (before …; Project Context Report (modules, dependencies); the test-case workbook; the regression history in the testing …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/regression-impact-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-retest-validation-agent · **Downstream:** test-architect, qa-test-planning-agent, qa-lead, qa-retest-validation-agent, the user
- **Parallel:** Yes, during planning; read-only.
- **Ask qa-lead before:** recommending a full-suite run, or leaving out a flow that an inferred link marks as possibly affected.

### `qa-retest-validation-agent`
- **File:** [.claude/agents/08-regression-retesting/qa-retest-validation-agent.md](../.claude/agents/08-regression-retesting/qa-retest-validation-agent.md) · **Phase:** Phase 08, Regression & retesting
- **Primary responsibility:** Retesting reported issues, verdicts, sanity and nearby regression around fixes, authorised status updates
- **Skills:** qa-hero-orchestrator, qa-regression-testing, qa-issue-management, qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-test-data-preservation
- **Required input:** The issue list path (and the IDs to retest, if limited); the build to verify; run-context.md: base URL, accounts, data reservations, the named writer, the issue-ID block (for new defects); The user's authorisation for issue-list updates (yes / no)
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/retest-<taskID>-<YYYYMMDD>.md`, `SQA-Evidence/Retesting/<IssueID>/`
- **Upstream:** the user, qa-orchestration-coordinator · **Downstream:** qa-evidence-validation-agent, bug-reporting-agent, qa-failure-triage-agent, qa-regression-impact-agent
- **Parallel:** Yes, per issue on reserved data. Status writes go through the named writer.
- **Ask qa-lead before:** giving a verdict when the original steps can no longer run as written (e.g. the UI changed), or reopening a closed issue.

### `qa-coverage-audit-agent`
- **File:** [.claude/agents/09-release-readiness/qa-coverage-audit-agent.md](../.claude/agents/09-release-readiness/qa-coverage-audit-agent.md) · **Phase:** Phase 09, Final QA audit & release readiness
- **Primary responsibility:** Coverage measurement in every dimension, with denominators; gaps
- **Skills:** qa-hero-orchestrator, qa-test-coverage-analysis, qa-page-action-coverage
- **Required input:** The plan's coverage targets; the page and action ledgers; the traceability matrix; the test-case workbook …; The agents' matrices and reports for the run; the supported browsers, viewports, themes, languages and roles …
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/coverage-audit-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-exploratory-testing-agent, qa-test-analyst, qa-checker · **Downstream:** qa-lead, test-architect, qa-reporting-agent, qa-manager
- **Parallel:** After qa-checker, in the order of the results path (`agent-communication-rules §6`); read-only.
- **Ask qa-lead before:** counting a Blocked or N/A item toward coverage, or using a denominator other than the plan's.

### `qa-reporting-agent`
- **File:** [.claude/agents/09-release-readiness/qa-reporting-agent.md](../.claude/agents/09-release-readiness/qa-reporting-agent.md) · **Phase:** Phase 09, Final QA audit & release readiness
- **Primary responsibility:** Consolidated final report, developer handover (approved by qa-lead), the run summary for the testing memory (`testing-modes §6`)
- **Skills:** qa-hero-orchestrator, qa-issue-management
- **Required input:** see §4 of the agent file
- **Expected output:** the 12-part standard output (`agent-communication-rules §7`); files: `artifacts/reports/qa-final-report-<taskID>-<YYYYMMDD>.md`, `artifacts/reports/developer-handover-<taskID>-<YYYYMMDD>.md`
- **Upstream:** qa-orchestration-coordinator, qa-lead, qa-manager · **Downstream:** qa-lead, qa-manager, bug-reporting-agent
- **Parallel:** No: last, after the coverage audit and qa-checker.
- **Ask qa-lead before:** releasing the developer handover, or leaving a finding out of the report.

## 3. Skills

Skill folders stay flat (`.claude/skills/<skill>/SKILL.md`), the only layout Claude Code discovers. Categories follow the STLC and come from `qa-hero-orchestrator` §5.

| Category | Skill | Purpose | When to invoke | Used by (agents) | Works with (skills it names) | Runs |
|---|---|---|---|---|---|---|
| 00 Orchestration & run control | `qa-cpu-resource-guard` | The one place for CPU and memory rules: concurrency of agents, browsers and workers | whenever a QA run will start more than one agent, browser instance or Playwright worker, or any heavy test run (full … | qa-cross-browser-agent, qa-environment-readiness-agent, qa-failure-triage-agent, qa-orchestration-coordinator, qa-performance-agent, sdet-automation-engineer | — | Run-wide limit, checked before every parallel start |
| 00 Orchestration & run control | `qa-hero-orchestrator` | Task understanding, routing, planning, parallelism, enforcing the shared rules (`.claude/rules/`), consolidation, final … | FIRST for any QA / SQA task, before any other qa-* skill | all agents | all skills (it routes to them) | Once per task, first |
| 01–02 Strategy & test design | `qa-testing-methodology-strategist` | The testing decision layer: which methods and techniques, why, when and in what order; risk level per feature; method → … | when a new testing task starts (right after qa-hero-orchestrator, before any execution skill runs) and whenever someone … | qa-test-planning-agent, test-architect | qa-cpu-resource-guard, qa-drive-evidence, qa-edge-case-discovery, qa-evidence-naming, qa-functional-testing, qa-issue-management, qa-regression-testing, qa-screenshot-annotation, qa-test-coverage-analysis | Once per task, before execution |
| 03 API & integration | `qa-api-integration-testing` | API contract: endpoint inventory, status codes, schema, validation and error handling | when testing a REST or GraphQL API or the API behind a UI | calculation-logic-agent, qa-api-testing-agent, qa-security-testing-agent, react-integration-agent, sdet-automation-engineer | qa-auth-role-permission, qa-data-integrity-testing, qa-drive-evidence, qa-edge-case-discovery, qa-evidence-naming, qa-issue-management, qa-performance-testing, qa-screenshot-annotation | Parallel; write calls on shared data run sequentially |
| 04 Functional & exploratory | `qa-autonomous-exploratory-testing` | Charter-based exploration: journeys, tours, unexpected behaviour, missing features | when an application should be explored without (or beyond) predefined test cases | qa-exploratory-testing-agent | qa-cpu-resource-guard, qa-edge-case-discovery, qa-failure-root-cause-analysis, qa-issue-management, qa-page-action-coverage, qa-screenshot-annotation, qa-test-coverage-analysis | Parallel per charter |
| 04 Functional & exploratory | `qa-calculation-testing` | Independent expected values: totals, tax, discount, commission, rounding, dates, currency | when an application computes numbers or applies business rules | calculation-logic-agent, qa-test-analyst | qa-drive-evidence, qa-evidence-naming, qa-issue-management, qa-page-action-coverage, qa-screenshot-annotation | Parallel, on reserved data |
| 04 Functional & exploratory | `qa-edge-case-discovery` | Scenario-level edge cases from business rules: interruptions, repetition, invalid transitions, time | when looking for unusual or overlooked scenarios that existing test cases miss | qa-edge-case-agent, qa-test-analyst, qa-test-data-agent | qa-autonomous-exploratory-testing, qa-calculation-testing, qa-data-integrity-testing, qa-failure-root-cause-analysis, qa-functional-testing, qa-issue-management, qa-screenshot-annotation | Parallel, on reserved data |
| 04 Functional & exploratory | `qa-functional-testing` | Feature behaviour: CRUD flows, validation, search/filter/sort/pagination, per-field EP/BVA, messages | when asked to test a feature, form, module or CRUD flow | automation-code-review-agent, qa-edge-case-agent, qa-engineer, qa-test-analyst, qa-test-data-agent, sdet-automation-engineer | qa-data-integrity-testing, qa-drive-evidence, qa-edge-case-discovery, qa-evidence-naming, qa-issue-management, qa-screenshot-annotation | Parallel per module, on reserved data |
| 04 Functional & exploratory | `qa-page-action-coverage` | Systematic inventory and execution of every page and action per role; page and action ledgers | when asked for complete or full application testing, to test "every page" or "every button", to map an app, or to prove … | qa-coverage-audit-agent, qa-engineer, qa-exploratory-testing-agent, qa-lead, rtl-localization-agent | qa-auth-role-permission, qa-autonomous-exploratory-testing, qa-calculation-testing, qa-cpu-resource-guard, qa-drive-evidence, qa-evidence-naming, qa-functional-testing, qa-issue-management, qa-screenshot-annotation, qa-test-coverage-analysis | Parallel per role and module |
| 05 Test data & database | `qa-data-integrity-testing` | Data correct everywhere: cross-panel/role sync, UI ↔ API ↔ export, relations, duplicates, concurrency | when data must be proven correct and consistent everywhere it appears | calculation-logic-agent, qa-database-validation-agent, react-integration-agent | qa-api-integration-testing, qa-auth-role-permission, qa-calculation-testing, qa-cpu-resource-guard, qa-failure-root-cause-analysis, qa-functional-testing, qa-issue-management, qa-performance-testing, qa-screenshot-annotation | Sequenced around the write it checks |
| 05 Test data & database | `qa-test-data-preservation` | The registry of every entity testing creates (`.env.test-data.local`), its statuses, protection after a failure, the … | when testing creates, uses, changes or would clean up test data | automation-code-review-agent, bug-reporting-agent, calculation-logic-agent, qa-accessibility-agent, qa-api-testing-agent, qa-cross-browser-agent, qa-database-validation-agent, qa-edge-case-agent, qa-engineer, qa-environment-readiness-agent, qa-evidence-validation-agent, qa-exploratory-testing-agent, qa-failure-triage-agent, qa-orchestration-coordinator, qa-performance-agent, qa-retest-validation-agent, qa-security-testing-agent, qa-test-data-agent, qa-test-planning-agent, qa-visual-regression-agent, react-integration-agent, responsive-theme-agent, rtl-localization-agent, sdet-automation-engineer | qa-data-integrity-testing, qa-evidence-naming, qa-failure-root-cause-analysis, qa-issue-management, qa-regression-testing, qa-screenshot-annotation | Around every test that uses data; parallel writers are safe |
| 06 Accessibility & security | `qa-accessibility-testing` | WCAG: keyboard, focus, names and labels, contrast, ARIA, reflow | when checking whether an application is usable by people with disabilities or keyboard-only users | qa-accessibility-agent | qa-issue-management, qa-responsive-testing, qa-screenshot-annotation, qa-theme-testing, qa-ui-ux-testing | Parallel |
| 06 Accessibility & security | `qa-auth-role-permission` | Login, sessions, roles, permissions, direct URL/API access, IDOR, escalation | when testing login, logout, sessions, user roles or permissions | qa-security-testing-agent | qa-api-integration-testing, qa-data-integrity-testing, qa-issue-management, qa-page-action-coverage, qa-screenshot-annotation | Parallel on its own accounts; never alongside permission changes |
| 07 Cross-browser, responsive & localization | `qa-cross-browser-testing` | Supported-browser compatibility matrix | when an application must work across the browsers it supports | qa-cross-browser-agent | qa-cpu-resource-guard, qa-failure-root-cause-analysis, qa-issue-management, qa-responsive-testing, qa-screenshot-annotation, qa-visual-regression-testing | Parallel within the CPU limit |
| 07 Cross-browser, responsive & localization | `qa-responsive-testing` | Viewport matrix: layout, navigation, tables, modals, touch | when checking layouts across screen sizes | responsive-theme-agent | qa-drive-evidence, qa-evidence-naming, qa-issue-management, qa-page-action-coverage, qa-screenshot-annotation | Parallel |
| 07 Cross-browser, responsive & localization | `qa-rtl-language-testing` | Languages, RTL/LTR, translations, switching | when an application supports more than one language or any RTL language | rtl-localization-agent | qa-drive-evidence, qa-evidence-naming, qa-issue-management, qa-screenshot-annotation | Parallel, on its own accounts |
| 07 Cross-browser, responsive & localization | `qa-theme-testing` | Dark and light themes, per-theme contrast, persistence | when an application offers dark and light (or other) themes | responsive-theme-agent | qa-drive-evidence, qa-evidence-naming, qa-issue-management, qa-screenshot-annotation | Parallel, on its own accounts |
| 08 Visual & UI | `qa-ui-ux-testing` | Visual consistency, overlap, assets, component states (loading/empty/error) on single screens | when reviewing the visual quality of single screens | qa-engineer, responsive-theme-agent | qa-accessibility-testing, qa-drive-evidence, qa-evidence-naming, qa-issue-management, qa-screenshot-annotation, qa-visual-regression-testing | Parallel |
| 08 Visual & UI | `qa-visual-regression-testing` | Baseline vs current comparison; baseline management | when the UI must be compared with an earlier version or approved reference | qa-visual-regression-agent | qa-cpu-resource-guard, qa-cross-browser-testing, qa-issue-management, qa-responsive-testing, qa-rtl-language-testing, qa-screenshot-annotation, qa-theme-testing, qa-ui-ux-testing | Needs stable pages; not alongside changes to them |
| 09 Performance | `qa-performance-testing` | Page and API timings, Web Vitals, request hygiene, assets, the app's resource growth | when pages or actions are slow, before a release, or when performance testing is requested | qa-performance-agent | qa-api-integration-testing, qa-cpu-resource-guard, qa-failure-root-cause-analysis, qa-issue-management, qa-screenshot-annotation | Alone on the machine |
| 10 Evidence & documentation | `qa-drive-evidence` | Drive upload, verification and access; the Reference-cell link rule | when issue screenshots (annotated or combined) must be uploaded to the project's Google Drive folder, when an issue or … | bug-reporting-agent, calculation-logic-agent, qa-accessibility-agent, qa-api-testing-agent, qa-cross-browser-agent, qa-database-validation-agent, qa-edge-case-agent, qa-engineer, qa-evidence-validation-agent, qa-exploratory-testing-agent, qa-performance-agent, qa-retest-validation-agent, qa-security-testing-agent, qa-visual-regression-agent, react-integration-agent, responsive-theme-agent, rtl-localization-agent, sdet-automation-engineer | qa-evidence-naming, qa-issue-management, qa-screenshot-annotation | Parallel, per issue |
| 10 Evidence & documentation | `qa-evidence-naming` | Evidence filenames and the `SQA-Evidence/` folders (single source of truth) | when naming, renaming, storing or validating any QA screenshot or evidence file (actual, annotated, combined, retest), … | bug-reporting-agent, calculation-logic-agent, qa-accessibility-agent, qa-api-testing-agent, qa-checker, qa-cross-browser-agent, qa-database-validation-agent, qa-edge-case-agent, qa-engineer, qa-evidence-validation-agent, qa-exploratory-testing-agent, qa-performance-agent, qa-retest-validation-agent, qa-security-testing-agent, qa-visual-regression-agent, react-integration-agent, responsive-theme-agent, rtl-localization-agent, sdet-automation-engineer | qa-drive-evidence | Parallel |
| 10 Evidence & documentation | `qa-screenshot-annotation` | Capture, annotate, combine and verify screenshots with nothing blurred, masked or covered (evidence-rules §5); … | whenever any agent or skill finds a new confirmed bug, failure or defect, or a retest result needs evidence | bug-reporting-agent, calculation-logic-agent, qa-accessibility-agent, qa-api-testing-agent, qa-cross-browser-agent, qa-database-validation-agent, qa-edge-case-agent, qa-engineer, qa-evidence-validation-agent, qa-exploratory-testing-agent, qa-performance-agent, qa-retest-validation-agent, qa-security-testing-agent, qa-visual-regression-agent, react-integration-agent, responsive-theme-agent, rtl-localization-agent, sdet-automation-engineer | qa-drive-evidence, qa-evidence-naming, qa-issue-management | Parallel, per issue |
| 11 Defect management & RCA | `qa-failure-root-cause-analysis` | Classifying failures (the root-cause categories, or Unknown – insufficient evidence); confirmed cause vs hypothesis | when a test, check or application behaviour failed and the cause is not yet proven | automation-code-review-agent, qa-api-testing-agent, qa-checker, qa-database-validation-agent, qa-engineer, qa-exploratory-testing-agent, qa-failure-triage-agent, qa-performance-agent, qa-security-testing-agent, react-integration-agent, sdet-automation-engineer | qa-cpu-resource-guard, qa-cross-browser-testing, qa-issue-management, qa-performance-testing, qa-regression-testing, qa-screenshot-annotation | Parallel, per failure |
| 11 Defect management & RCA | `qa-issue-management` | Issue list (workbook, Google Sheet or tracker): duplicate detection, new issues, status updates, the standard issue … | when reading or updating a project's issue list (Excel workbook, Google Sheet or issue tracker) | bug-reporting-agent, calculation-logic-agent, project-context-analyzer, qa-accessibility-agent, qa-api-testing-agent, qa-cross-browser-agent, qa-database-validation-agent, qa-edge-case-agent, qa-engineer, qa-exploratory-testing-agent, qa-failure-triage-agent, qa-orchestration-coordinator, qa-performance-agent, qa-reporting-agent, qa-retest-validation-agent, qa-security-testing-agent, qa-visual-regression-agent, react-integration-agent, responsive-theme-agent, rtl-localization-agent, sdet-automation-engineer | qa-drive-evidence, qa-regression-testing, qa-screenshot-annotation, qa-test-data-preservation | Reads in parallel; one writer at a time |
| 12 Regression & retesting | `qa-regression-testing` | Retesting existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify) and impact-based regression | when retesting existing bugs from an issue list ("bug fixed, please verify", "retest the issues"), or for regression … | qa-engineer, qa-lead, qa-manager, qa-regression-impact-agent, qa-retest-validation-agent, sdet-automation-engineer | qa-drive-evidence, qa-evidence-naming, qa-issue-management, qa-screenshot-annotation, qa-test-data-preservation | Retests before regression; regression parallel per module |
| 13 Reporting & quality gates | `qa-test-coverage-analysis` | Coverage measurement across requirements, modules, roles, browsers and viewports; gaps | when someone asks what has and has not been tested | qa-coverage-audit-agent, qa-lead, qa-test-analyst, qa-test-planning-agent | qa-edge-case-discovery, qa-issue-management, qa-page-action-coverage, qa-testing-methodology-strategist | After execution |

Inputs and outputs of each skill: its *Required inputs* and *Output format* sections (or *Required Inputs and Outputs*, *Output*), in `.claude/skills/<skill>/SKILL.md`.
