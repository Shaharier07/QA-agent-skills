# QA-agent-skills

Reusable **Software Quality Assurance skills** and **specialised QA agents** for [Claude Code](https://claude.com/claude-code). They work like an enterprise QA team covering the whole software testing life cycle (STLC), from project understanding and test planning to execution, evidence validation, defect management, regression testing, quality audits and release readiness. Every bug comes with annotated screenshot evidence and a record you can trace.

There is no framework and no application in this repo: only agents, skills and rules in `.claude/`, the architecture documents in `docs/`, and a validator in `scripts/`.

## Directory overview
```
.claude/
├── CLAUDE.md                       makes a QA session act as the coordinator
├── agents/                         33 agents (the workers), one folder per STLC phase
│   ├── orchestration/              qa-orchestration-coordinator: the central brain, the only dispatcher
│   ├── 01-strategy/                project understanding & QA strategy
│   ├── 02-test-planning/           test planning & design
│   ├── 03-readiness/               environment & test readiness
│   ├── 04-functional-execution/    functional, API, integration, data and automation testing
│   ├── 05-specialist-testing/      security, accessibility, browsers, responsive & theme, RTL, visual, performance
│   ├── 06-evidence-validation/     evidence audit, independent re-verification, automation code review
│   ├── 07-defect-triage/           failure triage & RCA, bug reporting
│   ├── 08-regression-retesting/    change impact, retesting
│   └── 09-release-readiness/       coverage audit, final report
├── skills/                         27 skills (reusable capabilities), flat: <skill>/SKILL.md
└── rules/                          the shared rules every agent and skill follows (6 files)
docs/                               architecture, workflow, mapping, quality gates, orchestration guide
scripts/validate_qa_system.py       static validator; also regenerates docs/AGENT-SKILL-MAPPING.md
```
- **Agent folders:** Claude Code scans `.claude/agents/` recursively and identifies an agent by its `name`. A folder is the agent's home phase, not a mandatory step.
- **Testing memory:** each project you test gets `project-memory/<project-id>/` in its own root (or its existing history location): the results of every executed run, kept across runs (`testing-modes §6`).
- **Skill folders:** skills stay flat, because Claude Code only discovers `.claude/skills/<skill>/SKILL.md`. Their categories are in the table below.

## How it works
- **Agents are responsible workers; skills are reusable capabilities.** One skill serves several agents (e.g. `qa-api-integration-testing` serves five), and no procedure is written twice.
- **`qa-orchestration-coordinator` is the central brain.**
  - It starts with `qa-hero-orchestrator`, and has `qa-testing-methodology-strategist` decide the methods.
  - It dispatches only the agents the task needs, by dependency, in parallel where safe.
  - Agents never call each other: every other agent has the Agent tool removed (`disallowedTools: Agent`).
- **Roles:**
  - **`qa-manager`** owns process, resources and governance: objectives, entry and exit criteria, capacity, escalations, the release sign-off.
  - **`qa-lead`** owns daily execution, priorities and quality decisions: tasks, conflicting findings, approvals within a brief, the readiness recommendation.
- **Testing is the default** (`.claude/rules/testing-modes.md`). Every request is classified first:
  - **Testing Mode:** the agents test the application and never write automation code.
  - **Automation Code Generation, Review or Execution Mode:** only when you explicitly ask for automation code, its review or running existing scripts. Only then do `sdet-automation-engineer` and `automation-code-review-agent` run.
  - Every run that executes tests is saved to the project's testing memory.
- **Quality gates:** nothing is called a confirmed bug, a Pass, *Complete* or *Ready* without the evidence `.claude/rules/quality-gates.md` requires.

| Read | For |
|---|---|
| [`docs/QA-AGENT-ARCHITECTURE.md`](docs/QA-AGENT-ARCHITECTURE.md) | Architecture, phases, responsibilities, dependencies |
| [`docs/QA-EXECUTION-WORKFLOW.md`](docs/QA-EXECUTION-WORKFLOW.md) | STLC sequence, sequential vs parallel, conditional and change-type execution |
| [`docs/AGENT-SKILL-MAPPING.md`](docs/AGENT-SKILL-MAPPING.md) | Every agent's skills, inputs, outputs, upstream, downstream, parallel use; every skill's use (generated) |
| [`docs/QA-QUALITY-GATES.md`](docs/QA-QUALITY-GATES.md) | Entry and exit criteria, bug and result gates, release readiness |
| [`docs/QA-ORCHESTRATION-GUIDE.md`](docs/QA-ORCHESTRATION-GUIDE.md) | How the coordinator works, delegation, failure handling, approval checkpoints |

## Recommended workflow
1. **Start the coordinator** (see *Usage*) and give it the request, the URL or build, accounts per role and your authorisations (writes, issue-list updates, tests of delete functions, Drive folder). It tests by default; say so explicitly when you want automation code.
2. **It decides before testing:**
   - project context;
   - a Testing Strategy Report (methods, order and owner per method);
   - for a full cycle, the QA Manager's approval.
3. **It runs only the phases the task needs:**
   - planning and test design;
   - the readiness gate;
   - execution, functional and specialist, in parallel where safe;
   - evidence validation;
   - defect triage and bug reporting;
   - retesting and regression;
   - coverage audit and final report.
4. **You get** the final QA report:
   - results with denominators;
   - confirmed bugs with evidence;
   - observations and questions;
   - blockers;
   - a readiness assessment (*Ready* / *Ready with risks* / *Not ready*).

## Skills (27)

**`qa-hero-orchestrator` is the top-level skill: every QA task starts with it.** It:
- understands the task and the project;
- discovers the available tools and picks the skills;
- plans the run, sequential or parallel;
- enforces the shared rules in `.claude/rules/`;
- consolidates the results and writes the final report.

Every other skill opens by pointing back to it.

**`qa-testing-methodology-strategist` is the testing decision layer.** The hero consults it at the start of every new testing task. It:
- decides which testing methods and techniques a feature needs, why, when and in what order;
- maps each method to the skill that executes it;
- lists what is excluded, and why.

The order follows risk and dependencies, so a payment flow and a profile page get different methods and sequences. It never executes tests itself.

The skills are project-independent:
- **Stack:** they adapt to the project's stack (React, Vue, Angular, Laravel, Node, Python, Java…), to REST or GraphQL, and to the project's roles and business rules.
- **Tools:** they discover the tools available rather than assuming Playwright, Cypress or Selenium is installed.

| Category | Skill | Purpose |
|---|---|---|
| **00 Orchestration & run control** | `qa-hero-orchestrator` | **Central controller**: task and project understanding, tool discovery, routing, execution planning and parallelism, enforcing the shared rules (`.claude/rules/`), conflict resolution, result consolidation, final report, skill authoring standard |
|  | `qa-cpu-resource-guard` | **The one place for CPU and memory rules**: checks before each agent or browser starts, one at a time, total CPU **below 95%** (aim below 85%), browser reuse, resource log |
| **01–02 Strategy & test design** | `qa-testing-methodology-strategist` | **Testing decision layer**: risk level per feature, method and technique selection (smoke vs sanity, retest vs regression, EP, BVA, decision table, state transition, pairwise, integration, non-functional), dependency-aware sequence and parallel groups, method → skill mapping, exclusions with reasons, capability gaps, the Testing Strategy Report |
| **03 API & integration** | `qa-api-integration-testing` | API contract: endpoint inventory from real traffic, status codes, schema, validation, error handling |
| **04 Functional & exploratory** | `qa-functional-testing` | CRUD flows; validation; search/filter/sort/pagination; positive, negative and boundary values; messages |
|  | `qa-autonomous-exploratory-testing` | Charter-based exploration: user journeys, tours, unexpected behaviour, missing features, unusual states |
|  | `qa-page-action-coverage` | Discover every page/role and every interactive element, execute every action, track **page** and **action** coverage separately |
|  | `qa-edge-case-discovery` | Scenario-level edge cases from business rules: repetition, double submit, interruptions, network loss, invalid transitions, time |
|  | `qa-calculation-testing` | Independent expected values: subtotal, discount, VAT/tax, commission, grand total, rounding, dates, currency |
| **05 Test data & database** | `qa-data-integrity-testing` | Data correct everywhere: cross-panel/role sync (live, refresh, re-login), UI = API = export, relations, missing/duplicate records, concurrency |
|  | `qa-test-data-preservation` | **Nothing is deleted after a test**: every user, order or document that testing creates is registered in `.env.test-data.local` by its tool `scripts/test_data_registry.py`; a failure preserves the data and links it to the defect; a deletion needs a person's approval and an audit entry; `scripts/scan_cleanup.py` finds teardown code that deletes business data |
| **06 Accessibility & security** | `qa-accessibility-testing` | WCAG 2.2 AA (or the project's target): keyboard, focus, names and labels, contrast, ARIA widgets, reflow |
|  | `qa-auth-role-permission` | Login, logout, sessions, role × resource matrix, direct URL/API access, IDOR, privilege escalation, permission changes |
| **07 Cross-browser, responsive & localization** | `qa-cross-browser-testing` | Supported-browser compatibility matrix: rendering, forms, JS, files, storage; engine fidelity stated |
|  | `qa-responsive-testing` | Viewport matrix (defaults 375×812, 390×844, 768×1024, 1366×768, 1920×1080): overflow, navigation, tables, modals, touch |
|  | `qa-theme-testing` | Dark and light mode on every page: per-theme contrast, whether components follow the theme, persistence |
|  | `qa-rtl-language-testing` | Every language; RTL/LTR layout; mirrored icons; mixed text; switching language without breaking anything |
| **08 Visual & UI** | `qa-visual-regression-testing` | Baseline vs current comparison under identical conditions; regression vs expected change vs dynamic data |
|  | `qa-ui-ux-testing` | Visual consistency, overlap, broken images and icons, loading/empty/error states on single screens |
| **09 Performance** | `qa-performance-testing` | Page loads and Web Vitals, API timings, duplicate/N+1 requests, asset sizes, the app's memory growth; no uncontrolled load |
| **10 Evidence & documentation** | `qa-screenshot-annotation` | **Required for every issue, automatically**: original plus a separate annotated PNG (rectangle, circle or highlight, arrow, numbers, label with values) with nothing blurred, masked or covered, checked pixel by pixel by its tool `scripts/evidence_image.py`, combined PNG when one image cannot explain the bug (one issue per image), test-case rows with Reference links |
|  | `qa-evidence-naming` | Single source of truth for evidence filenames and the `SQA-Evidence/` folders |
|  | `qa-drive-evidence` | Uploads annotated and combined images to the designated Drive folder and verifies name, size and access; owns the Reference-cell rule (Drive URL → local file link → empty, never invented) |
| **11 Defect management & RCA** | `qa-issue-management` | Issue list (workbook, Google Sheet or tracker): right worksheet, duplicate detection (a duplicate gets no new record or screenshots), new issues with the 16-item standard issue output, authorised retest updates |
|  | `qa-failure-root-cause-analysis` | Classifies failures (app bug, script, environment, data, network, browser, third party, flaky, expected) as confirmed or hypothesis |
| **12 Regression & retesting** | `qa-regression-testing` | **Retesting** existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify), impact-based regression, baseline comparison |
| **13 Reporting & quality gates** | `qa-test-coverage-analysis` | Requirement, module, role, browser and viewport coverage with stated denominators; gaps and recommended tests |

Every skill and agent follows the shared rules in `.claude/rules/`:
- never report Pass without executing the test;
- never skip a test silently;
- every failure includes the actual result and evidence;
- nothing is called confirmed, passed, complete or ready without the evidence the quality gates require;
- evidence screenshots keep 100% of the original information: nothing is blurred, masked, hidden, redacted or covered;
- existing Excel data is preserved;
- production data is never changed without authorisation;
- test data is registered and kept after every test, and deleted only when a person approves it;
- passwords, tokens and keys are named by their variable in reports, never written out;
- automation code is generated only when you explicitly ask for it;
- every executed run is saved to the project's testing memory.

## Rules (`.claude/rules/`) and `.claude/CLAUDE.md`

Claude Code loads these files automatically into every session and agent in the project. They are the single home of the shared rules: the skills and agents cite them (e.g. `evidence-rules §1`) instead of repeating them. Rules for a single agent live in that agent's §6, so they load only when that agent runs.

| File | Holds |
|---|---|
| `universal-qa-rules.md` | Project context first, no Pass without execution, coverage, quality validation, no duplicate issues, retesting, safety (incl. load testing), resources, project and platform independence (web, mobile, desktop, API), conduct of every agent |
| `agent-communication-rules.md` | Activation and dispatch (only the coordinator starts agents), the communication workflow, the phases, team rules 1–16 (incl. conflicting findings and approval checkpoints), results path, standard 12-part output, terms (severity, priority, statuses) |
| `evidence-rules.md` | The Issue Evidence Workflow, Excel and Drive rules, the Reference column rule, minimum bug content, evidence beyond screenshots, the screenshot preservation policy and its quality check (§5) |
| `quality-gates.md` | When a bug is confirmed, a result passed, a task complete and a release ready; who enforces each gate; phase entry and exit criteria |
| `testing-modes.md` | Testing Mode (the default) and the three automation modes, used only on your explicit request; what Testing Mode never does (no Playwright, Cypress or Selenium code, scripts, feature files or step definitions); the steps of automation code generation; the test execution memory (`project-memory/<project-id>/`) |
| `test-data-retention.md` | No automatic deletion of test data; harmless vs destructive cleanup; the registry and its seven statuses; what happens when a test fails; credentials; the approval a deletion needs; who does what per phase |

`.claude/CLAUDE.md` makes a normal session act as the coordinator for QA work: it starts with the hero skill, decides the methods with `qa-testing-methodology-strategist`, and starts only the agents the task needs.

## Agents (33)

A QA team organised by STLC phase. **`qa-orchestration-coordinator` is the entry point.** Its file holds the ownership matrix, the capability index, the request → agent routing table and the change-type routing table. Each agent's skills, inputs, outputs, neighbours and parallel use are in [`docs/AGENT-SKILL-MAPPING.md`](docs/AGENT-SKILL-MAPPING.md).

| Phase (folder) | Agent | Owns |
|---|---|---|
| **Orchestration** | `qa-orchestration-coordinator` | Central brain: agent selection by need, dependency-based dispatch, concurrency, tracking, output gate, routing of conflicts and approvals |
| **01 Strategy** | `project-context-analyzer` | Project Context Report: stack, architecture, modules, roles, workflows, integrations, resources, tools |
| | `test-architect` | Strategy and techniques (Testing Strategy Reports, with qa-testing-methodology-strategist), risk scores, coverage targets, quality gates, automation architecture, tool selection |
| | `qa-manager` | Process, resources and governance: QA plan and objectives, strategy approval, entry and exit criteria, capacity, escalations, metrics, release sign-off |
| | `qa-lead` | Daily execution: tasks and owners, priorities, progress, quality decisions (conflicting and unsupported findings), approvals, findings review, readiness recommendation |
| **02 Test planning** | `qa-test-planning-agent` | Test Execution Plan: scope, scenarios, risk priority, types, order, coverage targets, evidence |
| | `qa-test-analyst` | Requirement review (missing acceptance criteria, ambiguity, conflicts, rule gaps, questions) and test-case generation (positive, negative, boundary, edge, integration, roles), traceability |
| | `qa-test-data-agent` | Test data: datasets, reservations per agent, deletions a person approved |
| **03 Readiness** | `qa-environment-readiness-agent` | URLs, credentials, clients, tools, API, data, configuration → Ready / Partially Ready / Blocked |
| **04 Functional execution** | `qa-engineer` | Manual functional testing: test cases, pages, workflows, navigation and actions, forms, state and persistence; smoke on new builds |
| | `qa-exploratory-testing-agent` | Unscripted exploration, page and action discovery, untested features |
| | `qa-api-testing-agent` | REST / GraphQL contract, status, schema, negative cases, authentication, API errors |
| | `calculation-logic-agent` | Independent expected values for every calculation |
| | `react-integration-agent` | Frontend ↔ backend integration (any frontend): cross-role sync, UI = API, client state |
| | `qa-database-validation-agent` | Read-only storage checks: persistence, relations, duplicates, transactions |
| | `qa-edge-case-agent` | Scenario-level edge cases tied to business rules |
| | `sdet-automation-engineer` | Automation in the project's own framework: implementation, maintenance, execution, stabilisation of flaky tests |
| **05 Specialist testing** | `qa-security-testing-agent` | AuthN/authZ, RBAC, IDOR, sessions, input handling, data exposure (non-destructive, authorised scope) |
| | `qa-accessibility-agent` | WCAG: keyboard, focus, labels, contrast, ARIA, screen reader where available |
| | `qa-cross-browser-agent` | Supported-client compatibility matrix |
| | `responsive-theme-agent` | Viewports × themes on the current build |
| | `rtl-localization-agent` | Languages, RTL/LTR, translations, locale formats |
| | `qa-visual-regression-agent` | Baseline vs current across viewports, themes, directions |
| | `qa-performance-agent` | Page and API timings, Web Vitals, request hygiene (no load testing) |
| **06 Evidence & quality validation** | `qa-evidence-validation-agent` | Evidence audit in two passes: files, relevance, annotation, names, Drive uploads; then Reference links, records, evidence statuses |
| | `qa-checker` | Independent verification of results (false PASS / false FAIL); validation of the agent and skill system |
| | `automation-code-review-agent` | Independent review of automation code: assertions, locators, waits, hardcoded data, duplication, destructive cleanup, dependencies, maintainability |
| **07 Defect triage & RCA** | `qa-failure-triage-agent` | Failure classification with evidence (or *Unknown – insufficient evidence*, never a bug by default); flaky-test diagnosis across runs |
| | `bug-reporting-agent` | Issue records (the single writer): final dedupe, steps, severity and priority, Reference links, standard issue output |
| **08 Regression & retesting** | `qa-regression-impact-agent` | Change → impacted modules → targeted regression scope |
| | `qa-retest-validation-agent` | Retesting reported issues, sanity around fixes; status updates only when authorised |
| **09 Release readiness** | `qa-coverage-audit-agent` | Coverage in every dimension with denominators; gaps |
| | `qa-reporting-agent` | Consolidated final report and developer handover |

How the agents work together (rules in `.claude/rules/agent-communication-rules.md`):
- **Task-driven activation.** Only the coordinator starts agents, and only those the Testing Strategy Report and the routing tables need. Phases a task does not need are skipped.
- **One owner per task** (module × test type). Every agent lists what it does **not** do, and who owns it.
- **Agents do not call agents.** They request work through the *Hand-offs* in their output, and the coordinator dispatches it.
- **Conflicting findings** go to `qa-lead`, who decides after a re-execution by `qa-checker`. Only decisions that change scope, a deadline or the release risk go up to `qa-manager`.
- **Approval checkpoints** (rule 16). An agent stops an item and marks it *Awaiting approval (qa-lead)* before it goes outside its brief, cuts an item, changes another agent's verdict, or repeats a data-changing step. Each agent's own cases are in its *Ask qa-lead before* line. Your authorisations are only ever asked of you.
- **One writer per shared file.**
  - `run-context.md` and the run board belong to the coordinator.
  - The issue workbook, the test-case workbook and the bug register belong to the named writer (default `bug-reporting-agent`).
  - Issue IDs are reserved in blocks per agent, so parallel agents never collide.
- **Results path:** finding agent → failure triage (if unclear) → evidence validation → bug reporting → checker → coverage audit → reporting → QA Lead review → QA Manager assessment.
- **Standard output:** every agent reports in the same 12 parts, with the same terms: Agent, Task, Project Context, Testing Scope, Actions Performed, Execution Results, Issues Found, Evidence References, Blockers, Skills Used, Coverage Gaps, Completion Status.
- **Skills in agents:** every agent lists `qa-hero-orchestrator` first, then only the skills it runs; each listed skill is loaded into the agent's context. Testing procedures live in the skills and are never repeated in agent files.
- **One agent format:** 1 Agent Identity · 2 Scope of Responsibility · 3 Activation Conditions (incl. *Parallel*) · 4 Input Requirements · 5 Execution Workflow · 6 Testing and Analysis Rules · 7 Tool and Skill Selection · 8 Evidence and Validation · 9 Output Format · 10 Handoff Protocol (incl. *Ask qa-lead before*).

## Evidence and Excel conventions

`[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png` (details in `qa-evidence-naming`):
```
SQA-Evidence/Issues/BUG-001/BUG-001_Admin_Login_Actual_01.png
SQA-Evidence/Issues/BUG-001/BUG-001_Admin_Login_Annotated_01.png
SQA-Evidence/Issues/BUG-002/BUG-002_Vendor_Order_Combined_01.png
SQA-Evidence/Retesting/BUG-001/BUG-001_Admin_Login_Retest_01.png
```
- EvidenceType: `Actual`, `Annotated`, `Combined`, `Retest`, `RetestAnnotated`. Originals are never edited; annotations are separate files.
- **Screenshot preservation (zero tolerance, `evidence-rules §5`):** nothing in an evidence image is ever blurred, masked, redacted, covered, cropped away or resized, including names, emails, phone numbers and amounts. The label sits beside the screenshot, and outlines and arrows use only its empty areas. A defective image is rejected and regenerated from the untouched original. Text evidence (logs, request excerpts, reports) follows the same principle: every value as recorded. Only passwords, tokens and keys are named by their variable (`test-data-retention §6`).
- Because evidence and reports show everything else, personal data included, and a screenshot can show a credential, keep `SQA-Evidence/`, `artifacts/` and the Drive folder out of version control and limited to the people who may see that data. Prefer test accounts.
- A **combined screenshot** (annotated panels side by side / in sequence, each captioned, with a title line) is added when a bug spans several screens or states: multi-step flows, before/after, Admin vs Vendor, UI vs API, viewport/theme/language comparisons.
- Viewport, language or theme go at the end of Feature (`CheckoutMobile375`, `InvoiceArabicDark`).
- Files are never overwritten; a repeat takes the next Sequence.
- **Issue Evidence Workflow** (evidence-rules §1), automatic for every confirmed issue, whichever agent finds it:
  1. validate;
  2. duplicate check (a duplicate gets no new screenshots);
  3. issue ID;
  4. original + annotated (+ combined) screenshots;
  5. names;
  6. Drive upload and verification;
  7. Reference links;
  8. issue record;
  9. independent completeness check;
  10. the issue returned with its evidence status, `COMPLETED` or `BLOCKED at <step>: <reason>`.
- **Reference column** (owner `qa-drive-evidence`): only direct clickable file links, one per line.
  1. The verified Google Drive file URL (`https://drive.google.com/file/d/<id>/view`).
  2. If the upload failed, the verified local link (`file:///…/SQA-Evidence/Issues/<ID>/<file>.png`).
  3. If neither is accessible, empty.
  - Never filenames, descriptions, "Screenshot attached", "Drive upload failed", markdown labels or unverified URLs. Every link is checked before the workbook is saved.
- Excel allows one hyperlink per cell: the first link is the cell's hyperlink, and every link stays visible as text. A local `file:///` link opens only on a machine (or share) that has that path.

**Test data** (`test-data-retention`): CREATE → SAVE TO ENV → VERIFY → TEST → PRESERVE → REUSE.
- **Registry:** `.env.test-data.local` in the root of the project under test, one block per entity (`QA_TEST_USER_001_ID=…`). It is ignored by git, readable only by its owner, and written only by the tool, so parallel agents cannot overwrite each other. The project's `.env` is never touched.
- **Statuses:** `CREATED` → `ACTIVE` → (`FAILED_TEST_DATA` → `PRESERVED_FOR_REPRODUCTION`) and, only on request, `PENDING_APPROVAL_FOR_DELETION` → `APPROVED_FOR_DELETION` → `DELETED_WITH_AUDIT`.
- **Moving to another machine:** the registry holds working test credentials and is not in git. Hand it over through your own secure channel, or the preserved data cannot be used there.

Test-case Excel columns: Test Case ID, Module, Feature Name, Test Case Description, Test Data, Test Steps, Expected Result, Actual Result, Execution Status (Pass/Fail/Blocked/Not Executed), Priority, Bug ID, Screenshot Reference (direct links only).

## Usage

Copy `.claude/` into your project root, so the rules and `CLAUDE.md` load automatically.

**Invoke the team (recommended):**
```bash
claude --agent qa-orchestration-coordinator   # any QA request: picks, runs and tracks the agents
claude --agent qa-checker                     # validate the skills and agents against a target app
```
- **In a normal session:** ask, e.g. *"Verify the order totals on https://staging.example.com"*. `.claude/CLAUDE.md` makes the session act as the coordinator, and it picks `calculation-logic-agent` because the task needs it.
- **Every session in a QA-only project:** to make every session the coordinator, set `"agent": "qa-orchestration-coordinator"` in that project's `.claude/settings.json`.

**Testing vs automation code:**
- *"Test the checkout"* runs in **Testing Mode**. The agents test, save the results to the project's testing memory, and write no automation code.
- Automation code needs an explicit request:
  - *"Convert TC-CHK-001 to TC-CHK-010 into Playwright scripts"*: Automation Code Generation Mode;
  - *"Review the login specs"*: Automation Review Mode;
  - *"Run the smoke suite on staging"*: Automation Execution Mode.

**Use a skill directly:** invoke it by name in a session, e.g. `/qa-calculation-testing`, or ask for the task and let `qa-hero-orchestrator` choose. A skill run outside an agent still follows the shared rules and the quality gates.

**Requirements:**
- **Browser:** the agents expect a browser tool, e.g. a browser MCP, which may run Playwright underneath. In Testing Mode they never write scripts to drive a browser; without a browser tool, the browser checks are Blocked.
- **Excel:** Python with `openpyxl`, or Node with `exceljs`, for the Excel updates.
- **Test data:** Python 3.8 or later for the registry tool (standard library only). Without it, no test data is created.
- **Drive:** uploads need a connected and authorised Google Drive (a connector, or a configured `rclone`). Without it, uploads are reported as FAILED, no URL is written, and the Reference column gets the verified local file links instead.

## Validation

```bash
python3 scripts/validate_qa_system.py                  # static check of the whole system
python3 scripts/validate_qa_system.py --write-mapping  # also regenerates docs/AGENT-SKILL-MAPPING.md
python3 scripts/test_evidence_image.py                 # tests the annotate, combine and verify tool (needs Pillow)
python3 scripts/test_test_data_preservation.py         # tests the test-data registry and the cleanup scanner
```
The validator checks:
- frontmatter, the 10 agent sections and the phase folders;
- skill mappings and the evidence skills of every discovering agent;
- cross-references and rule-section references;
- the ownership matrix and the routing and change-type tables;
- the activation, parallel and approval lines;
- the screenshot preservation policy: the permanent rule word for word, the note in every evidence-related skill and agent, and no wording that allows masking, in images or text;
- the test-data policy: the permanent rule word for word, the skill in every agent that uses test data, the same statuses in rule and tool, and no wording that allows automatic cleanup or written-out credentials;
- the testing modes: the automation agents gated by mode, the mode in step 1 and in every brief, every rules file listed, the testing-memory writer;
- the docs and the README.

Set `QA_BANNED_TERMS` to list project names that must never appear in an agent. The validator never runs a test against an application.

**Status:** see [`validation/validation-report-20261208.md`](validation/validation-report-20261208.md). The independent checker validated the configuration and the evidence and Excel code paths, and the defects it found have been fixed. Runs against a real application and live agent runs are still **pending**: they need a target URL and Admin/Vendor credentials. Until then the system is **NOT READY**.
- **Since that report:** the agent team, the rules layer, the phase organisation and the docs were added. They pass the static validator, and Claude Code discovers all 33 agents in their phase folders and the skills. They have not yet been run against a real application; `claude --agent qa-checker` (system validation mode) does that once a target URL and test accounts are available.
- **Issue Evidence Workflow (2026-12-24):** it passed code tests:
  - the Python helpers for Reference links, the issue list and test-case rows (45 checks);
  - the Playwright annotate and combine helpers in headless Chromium (10 checks), since replaced by `evidence_image.py`.

  No live Drive upload or application run has been done yet.
- **Screenshot preservation (2026-12-30):** `evidence_image.py` passes its 23 tests, including the rejection of blurred, pixelated, boxed, overlaid, asterisked, cropped, resized and covered copies. Its output was also inspected on pages rendered in headless Chromium (desktop and mobile). It has not yet been used in a live agent run.
