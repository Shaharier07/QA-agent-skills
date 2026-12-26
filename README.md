# QA-agent-skills

Reusable **Software Quality Assurance skills** and **specialised QA agents** for [Claude Code](https://claude.com/claude-code). With them, an AI agent can test any project's application page by page and action by action, and every bug comes with annotated screenshot evidence and an Excel record you can trace.

There is no framework and no application in this repo: only skills (`.claude/skills/*/SKILL.md`) and agents (`.claude/agents/*.md`), each of which can be invoked on its own.

## Skills (26)

**`qa-hero-orchestrator` is the top-level skill: start every QA task with it.** It understands the task and the project, discovers the available tools, picks the skills, plans the run (sequential vs parallel), enforces the shared rules in `.claude/rules/`, consolidates the results and writes the final report. Every other skill opens by pointing back to it.

**`qa-testing-methodology-strategist` is the testing decision layer**, consulted by the hero at the start of every new testing task. It decides which testing methods and techniques a feature needs, why, when and in what order, maps each one to the skill that executes it, and lists what is excluded and why. The order follows risk and dependencies, so a payment flow and a profile page get different methods and sequences. It never executes tests itself.

The skills are project-independent. They adapt to the project's stack (React, Vue, Angular, Laravel, Node, Python, Java…), REST or GraphQL, roles and business rules, and they discover tools rather than assuming Playwright, Cypress or Selenium is installed.

| Group | Skill | Purpose |
|---|---|---|
| **Control** | `qa-hero-orchestrator` | **Central controller**: task and project understanding, tool discovery, routing, execution planning and parallelism, enforcing the shared rules (`.claude/rules/`), conflict resolution, result consolidation, final report, skill authoring standard |
| | `qa-testing-methodology-strategist` | **Testing decision layer**: risk level per feature, method and technique selection (smoke vs sanity, retest vs regression, EP, BVA, decision table, state transition, pairwise, integration, non-functional), dependency-aware sequence and parallel groups, method → skill mapping, exclusions with reasons, capability gaps, the Testing Strategy Report |
| | `qa-cpu-resource-guard` | **The one place for CPU and memory rules**: checks before each agent or browser starts, one at a time, total CPU **below 95%** (aim below 85%), browser reuse, resource log |
| **Discovery & coverage** | `qa-page-action-coverage` | Discover every page/role and every interactive element, execute every action, track **page** and **action** coverage separately |
| | `qa-autonomous-exploratory-testing` | Charter-based exploration: user journeys, tours, unexpected behaviour, missing features, unusual states |
| | `qa-test-coverage-analysis` | Requirement, module, role, browser and viewport coverage with stated denominators; gaps and recommended tests |
| **Functional & data** | `qa-functional-testing` | CRUD flows; validation; search/filter/sort/pagination; positive, negative and boundary values; messages |
| | `qa-edge-case-discovery` | Scenario-level edge cases from business rules: repetition, double submit, interruptions, network loss, invalid transitions, time |
| | `qa-calculation-testing` | Independent expected values: subtotal, discount, VAT/tax, commission, grand total, rounding, dates, currency |
| | `qa-data-integrity-testing` | Data correct everywhere: cross-panel/role sync (live, refresh, re-login), UI = API = export, relations, missing/duplicate records, concurrency |
| | `qa-api-integration-testing` | API contract: endpoint inventory from real traffic, status codes, schema, validation, error handling |
| **Access** | `qa-auth-role-permission` | Login, logout, sessions, role × resource matrix, direct URL/API access, IDOR, privilege escalation, permission changes |
| **UI & visual** | `qa-ui-ux-testing` | Visual consistency, overlap, broken images and icons, loading/empty/error states on single screens |
| | `qa-accessibility-testing` | WCAG 2.2 AA (or the project's target): keyboard, focus, names and labels, contrast, ARIA widgets, reflow |
| | `qa-visual-regression-testing` | Baseline vs current comparison under identical conditions; regression vs expected change vs dynamic data |
| | `qa-responsive-testing` | Viewport matrix (defaults 375×812, 390×844, 768×1024, 1366×768, 1920×1080): overflow, navigation, tables, modals, touch |
| | `qa-theme-testing` | Dark and light mode on every page: per-theme contrast, whether components follow the theme, persistence |
| | `qa-rtl-language-testing` | Every language; RTL/LTR layout; mirrored icons; mixed text; switching language without breaking anything |
| | `qa-cross-browser-testing` | Supported-browser compatibility matrix: rendering, forms, JS, files, storage; engine fidelity stated |
| **Non-functional** | `qa-performance-testing` | Page loads and Web Vitals, API timings, duplicate/N+1 requests, asset sizes, the app's memory growth; no uncontrolled load |
| **Change & failure** | `qa-regression-testing` | **Retesting** existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify), impact-based regression, baseline comparison |
| | `qa-failure-root-cause-analysis` | Classifies failures (app bug, script, environment, data, network, browser, third party, flaky, expected) as confirmed or hypothesis |
| **Evidence & issues** | `qa-screenshot-annotation` | **Required for every issue, automatically**: original plus annotated PNG (rectangle, circle or highlight, arrow, label with values), combined PNG when one image cannot explain the bug (one issue per image), test-case rows with Reference links |
| | `qa-evidence-naming` | Single source of truth for evidence filenames and the `SQA-Evidence/` folders |
| | `qa-issue-management` | Issue list (workbook, Google Sheet or tracker): right worksheet, duplicate detection (a duplicate gets no new record or screenshots), new issues with the 16-item standard issue output, authorised retest updates |
| | `qa-drive-evidence` | Uploads annotated and combined images to the designated Drive folder and verifies name, size and access; owns the Reference-cell rule (Drive URL → local file link → empty, never invented) |

Every skill and agent follows the shared rules in `.claude/rules/`:
- never report Pass without executing the test;
- never skip a test silently;
- every failure includes the actual result and evidence;
- nothing is called confirmed, passed, complete or ready without the evidence the quality gates require;
- existing Excel data is preserved;
- production data is never changed without authorisation.

## Rules (`.claude/rules/`) and `.claude/CLAUDE.md`

Claude Code loads these files automatically into every session and agent in the project. They are the single home of the shared rules; the skills and agents cite them (e.g. `evidence-rules §1`) instead of repeating them.

| File | Holds |
|---|---|
| `universal-qa-rules.md` | Project context first, no Pass without execution, coverage, quality validation, no duplicate issues, retesting, safety, resources, project and platform independence (web, mobile, desktop, API), conduct of every agent |
| `agent-communication-rules.md` | Activation and dispatch (only the coordinator starts agents), the communication workflow, levels, team rules, results path, standard 12-part output, terms |
| `evidence-rules.md` | The Issue Evidence Workflow, Excel and Drive rules, the Reference column rule, minimum bug content, evidence beyond screenshots |
| `quality-gates.md` | When a bug is confirmed, a result passed, a task complete and a release ready, and who enforces each gate |

`.claude/CLAUDE.md` makes a normal session act as the coordinator for QA work: start with the hero skill, decide the methods with `qa-testing-methodology-strategist`, and start only the agents the task needs.

## Agents (33)

A QA team in four levels. **`qa-orchestration-coordinator` is the entry point**: it picks the agents a request needs, runs them in order (in parallel where safe, within the CPU limit), prevents duplicate work and collects the results. Its file holds the full ownership matrix and the request → agent routing table.

| Level | Agent | Owns |
|---|---|---|
| **1 Management & orchestration** | `qa-manager` | QA project plan, strategy approval, capacity, progress, risk and defect review, conflicting or unsupported findings, metrics, final QA assessment |
| | `qa-lead` | Plan → tasks and owners, priorities, dependencies, progress, execution quality, findings review, readiness recommendation |
| | `qa-orchestration-coordinator` | Agent and skill selection, workflow, dispatch, concurrency, tracking, output collection |
| | `test-architect` | Architecture analysis for testing, strategy, techniques (Testing Strategy Reports per module, with qa-testing-methodology-strategist), automation architecture, tool selection, gates, standards |
| **2 Analysis & planning** | `project-context-analyzer` | Project Context Report: stack, architecture, modules, roles, workflows, integrations, resources, tools |
| | `qa-environment-readiness-agent` | URLs, credentials, browsers, tools, API, data, configuration → Ready / Partially Ready / Blocked |
| | `qa-test-planning-agent` | Test Execution Plan: scope, scenarios, risk priority, types, order, coverage targets, evidence |
| | `qa-test-analyst` | Requirement review (missing acceptance criteria, ambiguity, conflicts, rule gaps, questions) and test-case generation (positive, negative, boundary, edge, integration, roles), traceability |
| **3 Core execution** | `qa-engineer` | Manual functional testing: test cases, pages, workflows, navigation and actions, forms, state and persistence; smoke on new builds |
| | `qa-checker` | Independent verification of results (false PASS / false FAIL); validation of the agent and skill system |
| | `sdet-automation-engineer` | Automation in the project's own framework: implementation, maintenance, execution, stabilisation of flaky tests |
| | `qa-exploratory-testing-agent` | Unscripted exploration, page and action discovery, untested features |
| | `qa-api-testing-agent` | REST / GraphQL contract, status, schema, negative cases, authentication, API errors |
| | `calculation-logic-agent` | Independent expected values for every calculation |
| | `react-integration-agent` | Frontend ↔ backend integration (any frontend): cross-role sync, UI = API, client state |
| **3 Specialist testing** | `qa-security-testing-agent` | AuthN/authZ, RBAC, IDOR, sessions, input handling, data exposure (non-destructive, authorised scope) |
| | `qa-accessibility-agent` | WCAG: keyboard, focus, labels, contrast, ARIA, screen reader where available |
| | `qa-visual-regression-agent` | Baseline vs current across viewports, themes, directions |
| | `qa-cross-browser-agent` | Supported-browser compatibility matrix |
| | `qa-performance-agent` | Page and API timings, Web Vitals, request hygiene (no load testing) |
| | `qa-edge-case-agent` | Scenario-level edge cases tied to business rules |
| | `responsive-theme-agent` | Viewports × themes on the current build |
| | `rtl-localization-agent` | Languages, RTL/LTR, translations, locale formats |
| | `qa-database-validation-agent` | Read-only storage checks: persistence, relations, duplicates, transactions |
| **4 Quality & reporting** | `bug-reporting-agent` | Issue records (the single writer): final dedupe, steps, severity, Reference links, standard issue output |
| | `qa-failure-triage-agent` | Failure classification with evidence (or *Unknown – insufficient evidence*, never a bug by default); flaky-test diagnosis across runs |
| | `qa-evidence-validation-agent` | Evidence audit in two passes: files, relevance, annotation, names, Drive uploads; then Reference links, records, evidence statuses |
| | `qa-coverage-audit-agent` | Coverage in every dimension with denominators; gaps |
| | `qa-regression-impact-agent` | Change → impacted modules → targeted regression scope |
| | `qa-test-data-agent` | Test data: datasets, reservations per agent, authorised cleanup |
| | `qa-reporting-agent` | Consolidated final report and developer handover |
| | `qa-retest-validation-agent` | Retesting reported issues, sanity around fixes; status updates only when authorised |
| | `automation-code-review-agent` | Independent review of automation code: assertions, locators, waits, hardcoded data, duplication, cleanup, dependencies, maintainability |

How the agents work together (rules in `.claude/rules/agent-communication-rules.md`):
- **Task-driven activation.** Only the coordinator starts agents, and only those the Testing Strategy Report needs. Every other agent has the Agent tool removed (`disallowedTools: Agent`), so no agent starts another and delegation never recurses.
- **One owner per task** (module × test type); every agent lists what it does **not** do and who owns it.
- **Agents do not call agents.** They request work through the *Hand-offs* in their output; the coordinator dispatches it. Conflicting findings go to `qa-manager`.
- **Quality gates.** The coordinator returns any output that claims a confirmed bug, a Pass or *Complete* without the evidence `quality-gates.md` requires.
- **One writer per shared file.** `run-context.md` and the run board belong to the coordinator. The issue workbook, the test-case workbook and the bug register belong to the named writer (default `bug-reporting-agent`). Issue IDs are reserved in blocks per agent, so parallel agents never collide.
- **Results path:** finding agent → failure triage (if unclear) → evidence validation → bug reporting → checker → coverage audit → reporting → QA Lead review → QA Manager assessment.
- **Standard output:** every agent reports in the same 12 parts, with the same terms: Agent, Task, Project Context, Testing Scope, Actions Performed, Execution Results, Issues Found, Evidence References, Blockers, Skills Used, Coverage Gaps, Completion Status.
- Every agent lists `qa-hero-orchestrator` first in its skills, and only the skills it runs (each listed skill is loaded into the agent's context). Testing procedures live in the skills, never repeated in agent files.
- **One agent format:** 1 Agent Identity · 2 Scope of Responsibility · 3 Activation Conditions · 4 Input Requirements · 5 Execution Workflow · 6 Testing and Analysis Rules · 7 Tool and Skill Selection · 8 Evidence and Validation · 9 Output Format · 10 Handoff Protocol.

## Evidence and Excel conventions

`[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png` (details in `qa-evidence-naming`):
```
SQA-Evidence/Issues/BUG-001/BUG-001_Admin_Login_Actual_01.png
SQA-Evidence/Issues/BUG-001/BUG-001_Admin_Login_Annotated_01.png
SQA-Evidence/Issues/BUG-002/BUG-002_Vendor_Order_Combined_01.png
SQA-Evidence/Retesting/BUG-001/BUG-001_Admin_Login_Retest_01.png
```
- EvidenceType: `Actual`, `Annotated`, `Combined`, `Retest`, `RetestAnnotated`. Originals are never edited; annotations are separate files.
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

Test-case Excel columns: Test Case ID, Module, Feature Name, Test Case Description, Test Data, Test Steps, Expected Result, Actual Result, Execution Status (Pass/Fail/Blocked/Not Executed), Priority, Bug ID, Screenshot Reference (direct links only).

## Usage

Copy `.claude/` into your project root, so the rules and `CLAUDE.md` load automatically, then:

```bash
claude --agent qa-orchestration-coordinator   # any QA request: picks, runs and tracks the agents
claude --agent qa-checker                     # validate the skills and agents (needs a target app)
```
Or ask in a normal session, e.g. *"Verify the order totals on https://staging.example.com"*: `.claude/CLAUDE.md` makes the session act as the coordinator, which picks `calculation-logic-agent` because the task needs it. To make every session in a QA-only project the coordinator, set `"agent": "qa-orchestration-coordinator"` in that project's `.claude/settings.json`.

The agents expect a browser tool (Playwright or a browser MCP), and Python with `openpyxl` (or Node with `exceljs`) for the Excel updates. Drive uploads need a connected and authorised Google Drive (connector or a configured `rclone`); without it, uploads are reported as FAILED, no URL is written, and the Reference column gets the verified local file links instead.

## Validation status

See [`validation/validation-report-20261208.md`](validation/validation-report-20261208.md). The independent checker validated the configuration and the evidence and Excel code paths, and the defects it found have been fixed. Runs against a real application and live agent runs are still **pending**: they need a target URL and Admin/Vendor credentials. Until then the system is **NOT READY**.

That report predates the agent team, the skills added on 2026-12-24 and the rules layer and agent format of 2026-12-26. Those passed a static check: frontmatter, the 10 agent sections, skill mappings, cross-references and rule-section references, the ownership matrix and capability index, the quality-gate and activation checks, and discovery of all 33 agents and 26 skills by Claude Code. They have not yet been run against a real application. `claude --agent qa-checker` (system validation mode) does that once a target URL and test accounts are available.

The Issue Evidence Workflow (2026-12-24) passed code tests: the Python helpers for Reference links, the issue list and test-case rows (45 checks), and the Playwright annotate and combine helpers in headless Chromium (10 checks). No live Drive upload or application run has been done yet.
