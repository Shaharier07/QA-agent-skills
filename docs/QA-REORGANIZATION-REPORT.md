# QA agent system: reorganisation report

**Status:** implemented on branch `qa-stlc-reorganization`.
- **Audit and design:** done (Stages A and B), and approved on 2026-12-26.
- **Decisions:**
  - the 9 phase folders for agents;
  - the 4 rules files kept flat (a 5th, `testing-modes.md`, was added afterwards by the user's rule: §12);
  - qa-lead decides conflicting findings;
  - a checkpoint commit first.
- **Checkpoint:** commit `e6fcf99` holds the state before the reorganisation.

No agent, skill or rule was deleted. Every agent name, skill name and rules file name is unchanged.

## 1. Before vs after
**Before (`e6fcf99`):**
```
.claude/
├── CLAUDE.md
├── agents/            33 agent files, flat
├── skills/            26 skills, flat
└── rules/             4 rules files
README.md
docs/QA-REORGANIZATION-PROPOSAL.md
```

**After:**
```
.claude/
├── CLAUDE.md
├── agents/
│   ├── orchestration/                qa-orchestration-coordinator
│   ├── 01-strategy/                  project-context-analyzer, test-architect, qa-manager, qa-lead
│   ├── 02-test-planning/             qa-test-planning-agent, qa-test-analyst, qa-test-data-agent
│   ├── 03-readiness/                 qa-environment-readiness-agent
│   ├── 04-functional-execution/      qa-engineer, qa-exploratory-testing-agent, qa-api-testing-agent, calculation-logic-agent,
│   │                                 react-integration-agent, qa-database-validation-agent, qa-edge-case-agent, sdet-automation-engineer
│   ├── 05-specialist-testing/        qa-security-testing-agent, qa-accessibility-agent, qa-cross-browser-agent, responsive-theme-agent,
│   │                                 rtl-localization-agent, qa-visual-regression-agent, qa-performance-agent
│   ├── 06-evidence-validation/       qa-evidence-validation-agent, qa-checker, automation-code-review-agent
│   ├── 07-defect-triage/             qa-failure-triage-agent, bug-reporting-agent
│   ├── 08-regression-retesting/      qa-regression-impact-agent, qa-retest-validation-agent
│   └── 09-release-readiness/         qa-coverage-audit-agent, qa-reporting-agent
├── skills/                           26 skills, flat; categories in qa-hero-orchestrator §5
└── rules/                            universal-qa-rules, agent-communication-rules, evidence-rules, quality-gates, testing-modes (§12)
docs/                                 QA-AGENT-ARCHITECTURE, QA-EXECUTION-WORKFLOW, AGENT-SKILL-MAPPING (generated),
                                      QA-QUALITY-GATES, QA-ORCHESTRATION-GUIDE, this report
scripts/validate_qa_system.py         validator and mapping generator
README.md
```

**Why skills and rules stay flat** (verified in the Claude Code docs and with a test project):
- **Agents:** Claude Code scans `.claude/agents/` recursively and identifies an agent by its `name`, so the phase folders are safe.
- **Skills:** only `.claude/skills/<skill>/SKILL.md` is discovered, so category folders would hide the skills.
- **Rules:** rules files without `paths:` load into every session, so agent-specific rules stay in each agent's §6.

## 2. Agent inventory (33)
| Agent | Primary responsibility | Secondary responsibilities |
|---|---|---|
| qa-orchestration-coordinator | Central brain: selects, sequences and dispatches agents; tracks them; applies the output gate | Run context and run board, issue-ID blocks, duplicate-work prevention, routing conflicts |
| qa-manager | QA project: objectives, scope, capacity, progress, delivery | Strategy approval, risk register, blocker escalation, final readiness assessment |
| qa-lead | Execution: tasks, assignments, priorities, progress | Execution-quality review, final findings review, readiness recommendation |
| test-architect | Technical approach: strategy, techniques, risk scores, coverage targets, quality gates | Automation architecture, tool selection, test data architecture, CI/CD integration |
| project-context-analyzer | Project Context Report: stack, architecture, modules, roles, workflows, resources, tools | Existing issue lists and test cases, MCP servers, read-only data structure |
| qa-test-planning-agent | Test Execution Plan: scope, scenarios, priority, order, dependencies | Coverage targets applied, evidence plan |
| qa-test-analyst | Requirement review and test-case generation, without duplicates | Traceability, clarification questions, requirement risks |
| qa-test-data-agent | Test-data needs, datasets, reservations per agent | Consistency checks, authorised cleanup |
| qa-environment-readiness-agent | Go / no-go for starting tests: URLs, accounts, clients, tools, API, configuration | Re-check after a build or data change |
| qa-engineer | Manual functional testing: test cases, pages, workflows, forms, state and persistence | Smoke on new builds, regression execution |
| qa-exploratory-testing-agent | Unscripted exploration; owner of the page and action ledger | Untested-feature list, edge leads |
| qa-api-testing-agent | REST/GraphQL contract, per-endpoint auth, API errors, API data consistency | Endpoint inventory for security and performance |
| calculation-logic-agent | Independent expected values for every computed figure | Comparison across UI, API, stored values, exports and roles |
| react-integration-agent | Frontend ↔ backend integration, cross-role sync, UI = API | Client state, duplicate requests that change behaviour |
| qa-database-validation-agent | Read-only storage checks: persistence, relations, duplicates, transactions | Before/after queries around other agents' actions |
| qa-security-testing-agent | Authentication, authorisation, RBAC, IDOR, sessions (non-destructive) | Security checklist, data exposure |
| qa-accessibility-agent | WCAG: keyboard, focus, names, contrast, ARIA, screen reader | Default theme contrast |
| qa-cross-browser-agent | Supported-client compatibility matrix | Engine differences for visual regression |
| responsive-theme-agent | Viewports × themes in the default language | Contrast in non-default themes |
| rtl-localization-agent | Languages, RTL/LTR, translations, locale formats | Non-default languages × viewports × themes |
| qa-visual-regression-agent | Baseline vs current comparison | Approved-baseline management |
| qa-edge-case-agent | Scenario-level edge cases from business rules | Numeric edge values handed to calculation-logic-agent |
| qa-performance-agent | Single-user timings, Web Vitals, request cost, build comparison | Light concurrency, only when authorised |
| sdet-automation-engineer | Automation: implementation, maintenance, execution | First-pass failure analysis, flaky-test stabilisation |
| automation-code-review-agent | Independent review of automation code | Findings handed to sdet-automation-engineer |
| qa-checker | Independent re-execution of results and evidence statuses | Validation of the agent and skill system itself |
| qa-evidence-validation-agent | Evidence audit: pass 1 (files) and pass 2 (records, Reference cells) | Enforces the evidence condition of `quality-gates §1` |
| qa-failure-triage-agent | Classifies unclear and bulk failures | Flaky diagnosis across runs |
| bug-reporting-agent | Named writer of the issue list: final dedupe, records, severity, priority | Reference links, bug register |
| qa-regression-impact-agent | Change → impacted modules → targeted regression scope | Change size for risk scores |
| qa-retest-validation-agent | Retests reported bugs and gives verdicts | Sanity and nearby regression around fixes, authorised status updates |
| qa-coverage-audit-agent | Coverage numbers with denominators, and gaps | Gate-relevant gaps listed first |
| qa-reporting-agent | Consolidated final report | Developer handover, regression history |


Per-agent skills, inputs, outputs, upstream and downstream agents, parallel use and approval line: [`AGENT-SKILL-MAPPING.md`](AGENT-SKILL-MAPPING.md).

## 3. Skill inventory (26), by when they are needed
| Category | Skill | Preloaded by (agents) |
|---|---|---|
| 00 Orchestration & run control | `qa-cpu-resource-guard` | qa-cross-browser-agent, qa-environment-readiness-agent, qa-failure-triage-agent, qa-orchestration-coordinator, qa-performance-agent, sdet-automation-engineer |
| 00 Orchestration & run control | `qa-hero-orchestrator` | all 33 agents (listed first) |
| 01–02 Strategy & test design | `qa-testing-methodology-strategist` | qa-test-planning-agent, test-architect (others read it on demand) |
| 03 API & integration | `qa-api-integration-testing` | calculation-logic-agent, qa-api-testing-agent, qa-security-testing-agent, react-integration-agent, sdet-automation-engineer |
| 04 Functional & exploratory | `qa-functional-testing` | automation-code-review-agent, qa-edge-case-agent, qa-engineer, qa-test-analyst, qa-test-data-agent, sdet-automation-engineer |
| 04 Functional & exploratory | `qa-autonomous-exploratory-testing` | qa-exploratory-testing-agent |
| 04 Functional & exploratory | `qa-page-action-coverage` | qa-coverage-audit-agent, qa-engineer, qa-exploratory-testing-agent, qa-lead, rtl-localization-agent |
| 04 Functional & exploratory | `qa-edge-case-discovery` | qa-edge-case-agent, qa-test-analyst, qa-test-data-agent |
| 04 Functional & exploratory | `qa-calculation-testing` | calculation-logic-agent, qa-test-analyst |
| 05 Test data & database | `qa-data-integrity-testing` | calculation-logic-agent, qa-database-validation-agent, react-integration-agent |
| 06 Accessibility & security | `qa-accessibility-testing` | qa-accessibility-agent |
| 06 Accessibility & security | `qa-auth-role-permission` | qa-security-testing-agent |
| 07 Cross-browser, responsive & localization | `qa-cross-browser-testing` | qa-cross-browser-agent |
| 07 Cross-browser, responsive & localization | `qa-responsive-testing` | responsive-theme-agent |
| 07 Cross-browser, responsive & localization | `qa-theme-testing` | responsive-theme-agent |
| 07 Cross-browser, responsive & localization | `qa-rtl-language-testing` | rtl-localization-agent |
| 08 Visual & UI | `qa-visual-regression-testing` | qa-visual-regression-agent |
| 08 Visual & UI | `qa-ui-ux-testing` | qa-engineer, responsive-theme-agent |
| 09 Performance | `qa-performance-testing` | qa-performance-agent |
| 10 Evidence & documentation | `qa-screenshot-annotation` | 18 agents (every agent that finds issues) |
| 10 Evidence & documentation | `qa-evidence-naming` | 19 agents (every agent that finds issues, plus qa-checker) |
| 10 Evidence & documentation | `qa-drive-evidence` | 18 agents (every agent that finds issues) |
| 11 Defect management & RCA | `qa-issue-management` | 21 agents (read-only duplicate check; bug-reporting-agent writes) |
| 11 Defect management & RCA | `qa-failure-root-cause-analysis` | 11 agents |
| 12 Regression & retesting | `qa-regression-testing` | qa-engineer, qa-lead, qa-manager, qa-regression-impact-agent, qa-retest-validation-agent, sdet-automation-engineer |
| 13 Reporting & quality gates | `qa-test-coverage-analysis` | qa-coverage-audit-agent, qa-lead, qa-test-analyst, qa-test-planning-agent |


Skills are shared capabilities, and no procedure exists twice. Category 02 (test design) has no separate skill: technique choice is in `qa-testing-methodology-strategist` §4.3, and EP and BVA are in `qa-functional-testing`.

## 4. Agent execution sequence
Reference order, not a checklist: the coordinator runs only the phases and agents a task needs.
- **Full detail:** [`QA-EXECUTION-WORKFLOW.md`](QA-EXECUTION-WORKFLOW.md) §1.
- **Normative order:** the coordinator's routing table and `agent-communication-rules §2` and §6.

1. **01 Strategy:** context ∥ readiness pre-check → test-architect → qa-manager (plan, capacity, strategy approval).
2. **02 Planning & design:** discovery, when there is no page inventory → planning → test-analyst → test-data → qa-lead (tasks).
3. **03 Readiness gate.**
4. **04 Functional ∥ 05 Specialist execution.**
5. **Results path:** triage → evidence pass 1 → bug reporting → evidence pass 2 → qa-checker.
6. **08 Retests, then regression.**
7. **09 Release readiness:** coverage audit → report → qa-lead recommendation → qa-manager assessment.

**Conditional execution:** the routing table by request, plus the new change-type table (API-only, UI, database, authentication, business rule, translations, framework, fixed bugs).

## 5. Agent-to-skill mapping
[`AGENT-SKILL-MAPPING.md`](AGENT-SKILL-MAPPING.md), generated from the agent files by `python3 scripts/validate_qa_system.py --write-mapping`. The validator reports it as stale when it drifts from the agent files.

## 6. Sequential vs parallel execution
[`QA-EXECUTION-WORKFLOW.md`](QA-EXECUTION-WORKFLOW.md) §2 has the diagram. Each agent's own constraint is the new **Parallel** line in its §3. Each skill's constraint is the new **Runs** column in `qa-hero-orchestrator` §5.

## 7. Duplicate responsibilities
No two agents duplicate each other. The overlaps, and how each is split:

| Overlap | How it is split |
|---|---|
| qa-manager ↔ qa-lead: both reviewed findings, conflicts and readiness | **Resolved:** qa-manager owns process, resources and governance; qa-lead owns daily execution, priorities and quality decisions, including conflicting findings (rule 14) and approvals (rule 16). |
| qa-test-analyst ↔ qa-edge-case-agent | Design (field boundaries) belongs to the analyst; execution of scenario-level edge cases belongs to the edge-case agent. |
| qa-api-testing-agent ↔ qa-security-testing-agent | The API agent checks per-endpoint 401/403; the security agent checks role access, IDOR and escalation. |
| react-integration-agent ↔ qa-database-validation-agent | Persistence seen through the app belongs to integration; with database access, storage checks belong to database validation. |
| calculation-logic-agent ↔ react-integration-agent | Calculation decides whether a figure is correct; integration decides whether it propagated. |
| responsive-theme-agent ↔ rtl-localization-agent ↔ qa-accessibility-agent | Responsive-theme covers the default language; RTL covers other languages; accessibility covers default-theme contrast. |
| qa-failure-triage-agent ↔ sdet-automation-engineer | The SDET does the first pass and stabilises tests; triage diagnoses unexplained, bulk and flaky failures. |
| qa-reporting-agent ↔ bug-reporting-agent | Reporting merges report entries; bug reporting owns issue-record dedupe. |
| qa-performance-agent ↔ react-integration-agent | Performance covers the cost of duplicate requests; integration covers their behaviour. |


**Agents proposed earlier but not created:**
- requirement review and test-case generation → qa-test-analyst;
- failure and flaky analysis → qa-failure-triage-agent;
- release quality → qa-manager and qa-lead;
- risk analysis → test-architect and qa-regression-impact-agent.

**Names in your phase list that are skills, not agents** (no new agent was needed):

| In your list | What it is | Run by |
|---|---|---|
| QA CPU Resource Guard | skill `qa-cpu-resource-guard` | coordinator (run limit), and every agent that starts browsers or workers |
| QA Autonomous Exploratory Testing Agent | skill `qa-autonomous-exploratory-testing`; the agent is `qa-exploratory-testing-agent` | qa-exploratory-testing-agent |
| QA Screenshot Annotation / Drive Evidence / Evidence Naming Skill | skills | every agent that finds issues; checked by qa-evidence-validation-agent |
| QA Test Coverage Analysis / Page Action Coverage Skill | skills | qa-coverage-audit-agent, qa-exploratory-testing-agent, qa-engineer |
| QA Failure Root Cause Analysis / Issue Management Skill | skills | qa-failure-triage-agent, bug-reporting-agent |
| QA Regression Testing Agent | skill `qa-regression-testing`, no agent | qa-regression-impact-agent (scope), qa-retest-validation-agent (retests), qa-engineer and sdet (execution) |
| QA Theme Testing Agent | skill `qa-theme-testing`, no agent | responsive-theme-agent |


**Placements changed from your phase list:**

| Agent | Your phase | Placed in | Reason |
|---|---|---|---|
| qa-api-testing-agent, qa-accessibility-agent | 02 Planning & design | Execution | They execute tests. Their *requirements* are defined in planning by qa-test-analyst and the strategist. |
| qa-security-testing-agent | 03 Readiness | Execution | It executes security tests. Readiness only records the authorised security scope. |
| qa-database-validation-agent | 03 Readiness | Execution | It verifies persistence around tests. Database *access* readiness is checked by qa-environment-readiness-agent. |
| qa-checker | 04 Execution | Evidence & quality validation | It independently re-verifies other agents' results; it is not a first-line tester. |
| calculation-logic-agent | 06 Defect management | Execution | It is the oracle for computed figures and finds the defects; it does not manage them. |
| qa-performance-agent, qa-visual-regression-agent | 07 / 04 | 05 Specialist testing | Option A was chosen. |
| sdet-automation-engineer, automation-code-review-agent | not listed | Execution / quality validation | Automation and its review. |


**Rule conflicts resolved** (nothing removed):

| Conflict | Resolution |
|---|---|
| Missing tool → *Not Executed* (accessibility and cross-browser skills and agents) vs *Blocked* (`universal-qa-rules §9`) | Changed to Blocked, as the rule says. Not Executed stays for items skipped on purpose. |
| Load testing worded three ways ("none" vs "unless a dedicated, authorised load test") | One wording in `universal-qa-rules §7`: never by this team; a dedicated load test needs your authorisation and its own plan and tool; light concurrency only when authorised. |
| Severity disagreements "go to qa-lead" vs rule 14 (qa-manager) | Now a qa-lead decision (rule 14), as your point 2 asks. |
| One scale for severity and priority | Separate scales: severity Critical–Low, priority P1–P4 (`agent-communication-rules §8`). |
| Triage "9 categories" vs the *Unknown – insufficient evidence* outcome | The categories stay; Unknown is an outcome, never a bug. |
| Hardcoded roles "anonymous, Admin, Vendor" in qa-page-action-coverage | "The roles the project has (e.g. …)". |


## 8. Missing capabilities
| Gap | Status |
|---|---|
| Entry and exit criteria per phase | **Added:** `quality-gates §6` |
| Change-type routing | **Added:** coordinator table, and `QA-EXECUTION-WORKFLOW.md` §3 |
| Approval checkpoints; QA Lead vs QA Manager | **Added:** rule 16, an *Ask qa-lead before* line in every agent, rule 14 sending conflicts to qa-lead |
| Parallel compatibility per agent and per skill | **Added:** the *Parallel* line in each agent's §3, the *Runs* column in hero §5 |
| A validator kept in the repository | **Added:** `scripts/validate_qa_system.py` |
| Native mobile and desktop methods in 5 skills (accessibility, cross-browser, visual regression, performance, page-action coverage) | **Open.** The agents carry "Other platforms" rules; the skills are still web-centric (§11) |
| Load and stress testing | **Deliberate gap** (`universal-qa-rules §7`): a dedicated, authorised load test with its own plan and tool |
| Installation, failover, UAT, white-box testing | Gaps listed by the strategist; reported, never claimed as covered |

## 9. Files created, updated, moved, removed
- **Moved (33):** every agent, from `.claude/agents/` into its phase folder (`git mv`, history kept).
- **Created:**
  - `docs/QA-AGENT-ARCHITECTURE.md`;
  - `docs/QA-EXECUTION-WORKFLOW.md`;
  - `docs/AGENT-SKILL-MAPPING.md` (generated);
  - `docs/QA-QUALITY-GATES.md`;
  - `docs/QA-ORCHESTRATION-GUIDE.md`;
  - `scripts/validate_qa_system.py`.
- **Renamed:** `docs/QA-REORGANIZATION-PROPOSAL.md` → this report.
- **Updated:**
  - **all 33 agents:**
    - the Team line names the phase;
    - a *Parallel* line in §3;
    - the approval line in §10;
  - **qa-manager and qa-lead:** the Lead/Manager split;
  - **the coordinator:**
    - the phase column in the ownership matrix;
    - the change-type routing;
    - the essentials asked up front;
    - the full-cycle order;
    - the route fixes;
  - **targeted fixes** in bug-reporting-agent, qa-evidence-validation-agent, qa-checker, qa-reporting-agent, qa-test-planning-agent, qa-test-analyst, qa-test-data-agent, qa-coverage-audit-agent, sdet-automation-engineer and qa-failure-triage-agent;
  - **rules:**
    - `agent-communication-rules`: the phase diagram, §3 Phases, rule 14, rule 16, the coordinator path;
    - `quality-gates`: §4 and the new §6;
  - **`.claude/CLAUDE.md`:** the coordinator path;
  - **`qa-hero-orchestrator` §5:** STLC categories and the *Runs* column;
  - **`qa-testing-methodology-strategist` §4.4:** no repeated checks around fixes;
  - **README.md:** rewritten.
- **Removed:** nothing.

## 10. Validation results
| Check | Result |
|---|---|
| `python3 scripts/validate_qa_system.py` | **0 problems** |
| Validator catches defects (8 planted: an agent outside a phase folder, a missing Parallel or approval line, a nested skill, a wrong phase table, a broken rule reference in a doc, an unknown agent in a doc, a hand-edited mapping) | All 8 caught |
| Claude Code discovery (2.1.358, `-p` in the repository) | All 33 QA agents found in their phase folders; all 26 skills found |
| Preservation against the checkpoint `e6fcf99` | Every removed line was an intended change: the Team-line wording, the matrix and inventory regrouping, the Lead/Manager split, the conflict routing, the root-cause wording. No other line lost content. |
| Scenario simulations A–F (documentation only, by an independent reviewer) | 17 problems found. All are fixed: see below |

**Scenario simulation:** an independent reviewer traced six requests through the files, as documentation only:
- A: a React e-commerce full cycle;
- B: a Laravel API change;
- C: a Flutter checkout;
- D: regression with existing test cases and an issue list;
- E: flaky CI tests;
- F: a retest with issue-list updates.

**No testing was performed.** The problems it found, and the fixes:

| Problem | Fix |
|---|---|
| **Blocking:** the security-test scope was never asked for up front, so login and permission checks would be Blocked and a full cycle *Not ready* by construction | The coordinator's step 1 now asks, in one message, for all of these, and records the authorisations: the security scope (always for a full cycle), the issue-list location or permission to create one, test-case workbook updates, CI run-history access, and the questions other agents need |
| The full-cycle order was inconsistent, and qa-manager ran before its inputs existed | One order everywhere: context ∥ readiness → architect → qa-manager (plan, capacity, approval) → discovery → planning → analyst → data → qa-lead |
| Conflicts were still routed to qa-manager in three agents | Routed to qa-lead (rule 14) |
| Feature and API-only routes were thinner than the Critical minimum; "narrow" was undefined | Narrow is defined. Critical and High features always get test-architect's report; the routing tables give the starting agents, not a cap |
| Regression without change information had no owner | qa-test-planning-agent plans it from the existing test cases, by risk |
| Retest sanity and regression tested the fixed areas twice | Checks already run around a fix are recorded, not repeated (strategist §4.4) |
| No definition of "stabilised" for flaky tests | Consecutive passes (default 10) with run IDs, plus a code review |
| The results path was ordered three ways; coverage ran both after and alongside qa-checker | One order (`agent-communication-rules §6`), stated in the diagram, the workflow doc and the Parallel lines |
| Test data ran in parallel with the test cases it depends on | Data for new test cases follows qa-test-analyst |
| A *Fixed* verdict on a Critical bug was never re-checked | It now triggers qa-checker and the QA Lead review |
| A Postman collection had two possible owners; smoke on an API-only project fell to qa-engineer | qa-api-testing-agent runs both (sdet only when the collection is in the automated suite) |
| "More than one testing agent" was undefined | Defined: the agents of phases 04–05 plus qa-retest-validation-agent |
| A fixed-bug change could widen a retest-only request | Regression runs only when the request includes it; otherwise it is recommended |
| Triage treated CI history as optional, and nobody asked for it | It is now requested up front and needed for flaky diagnosis |
| The coordinator asked for a URL only (mobile) | Now "the URL or app build" |

## 11. Remaining recommendations
1. **Run the system against a real application.** `claude --agent qa-checker` in system-validation mode needs a target URL or app build and test accounts. The README status stays **NOT READY** until then.
2. **Native mobile and desktop methods** for qa-accessibility-testing, qa-cross-browser-testing, qa-visual-regression-testing, qa-performance-testing and qa-page-action-coverage, e.g. TalkBack and VoiceOver, device × OS matrices, per-device baselines, app-start and frame metrics.
3. **Unify the three skill layouts.** 11 skills use the old 9-section layout and 4 use their own, so the mapping cannot extract their inputs and outputs automatically.
4. **Run the validator in CI** (`python3 scripts/validate_qa_system.py` exits 1 on problems), with `QA_BANNED_TERMS` set to your project names.
5. **A test-data skill.** Test-data procedures currently live only in qa-test-data-agent; extract them if another agent ever needs them.

## 12. Addendum: testing modes and test execution memory (2026-12-26)
The user's critical rule: **the default is testing, never automation code generation.** It also requires every executed run to be saved to a project-specific testing memory.

**New file:** `.claude/rules/testing-modes.md`, cited as `testing-modes §n`.
- §1 Mode selection, by the coordinator, before any task:
  - the four modes: Testing (the default), Automation Code Generation, Automation Review, Automation Execution;
  - no automatic switching;
  - what is never a request for automation.
- §2 Testing Mode: what it allows (browser tools, API clients, the skills' helpers) and the 7 things it never does; the output gate.
- §3–§5: the three automation modes and their agents and steps.
- §6 Test execution memory:
  - `project-memory/<project-id>/` (or the project's existing history), with its 5 files;
  - the coordinator writes it at run close, after the review;
  - verified results only, no secrets, one folder per project;
  - `NOT SAVED – <reason>` when it cannot be written.

**Updated:**
- **Rules:**
  - `universal-qa-rules`: 5 files; the memory in §10.1; snippets never saved as scripts;
  - `agent-communication-rules`: the mode in §1, in the briefs, in §4 and in part 2 of the output; the memory writer in rule 4; rule 11; results path step 11;
  - `quality-gates` §4: the mode and memory checks.
- **`.claude/CLAUDE.md`:** step 2, "Testing is the default".
- **The coordinator:**
  - the mode is classified in step 1 and recorded in `run-context.md`, with the project ID and the memory writer;
  - the mode is in every brief;
  - the output gate rejects automation code in Testing Mode;
  - hand-offs to the automation agents are not dispatched in Testing Mode;
  - the memory is written at run close;
  - every routing row that dispatches an automation agent names its mode.
- **sdet-automation-engineer:**
  - activates only in an automation mode;
  - automates only the test cases the user named;
  - changes scripts only when asked;
  - validates and summarises its code.
- **automation-code-review-agent:** automation modes only.
- **test-architect:** automation architecture only for an explicit generation request.
- **One line each** in qa-test-analyst, qa-test-planning-agent, qa-manager, qa-lead, qa-engineer, qa-retest-validation-agent and qa-failure-triage-agent.
- **Regression history moved to the testing memory:**
  - the coordinator saves it after the review, from qa-reporting-agent's run summary;
  - qa-regression-impact-agent and qa-manager read it there;
  - `artifacts/regression/history.md` is no longer a write target.
- **Other agents:** their Team lines name the 5 rules files.
- **Mode qualifiers added:**
  - in qa-cross-browser-agent, qa-regression-impact-agent and qa-retest-validation-agent;
  - in qa-checker's sample tasks: the automation agents are exercised only when the validation request includes automation.
- **Skills:**
  - `qa-hero-orchestrator`: mode first (§6), §2, §3, §7 table, §12 checks, §13 report line;
  - `qa-testing-methodology-strategist`: the manual-vs-automated row is mode-gated, and the history input includes the memory;
  - `qa-regression-testing`: the history is kept in the memory;
  - `qa-failure-root-cause-analysis`: a test is fixed only when the request covers it.
- **Docs:** the README, architecture §6 (Mermaid mode diagram), the execution workflow, the orchestration guide and the quality-gates doc.

**Validation:**
| Check | Result |
|---|---|
| `python3 scripts/validate_qa_system.py` (now also checks the modes) | **0 problems**; 5 rules files |
| Planted defects for the new checks (13): <ul><li>Testing Mode dropped from sdet's Do-not-activate list</li><li>an ungated description of automation-code-review-agent</li><li>a routing row without its mode</li><li>step 1 without the mode, and a brief without it</li><li>a Team line without the new file</li><li>CLAUDE.md without the new file</li><li>the old history file written again</li><li>an ungated strategist row</li><li>a wrong `testing-modes §` reference</li><li>a missing memory section</li><li>an agent tool line that offers the project's automation without a mode</li><li>a coordinator that no longer saves the memory after the review</li></ul> | All 13 caught; the unchanged copy passes |
| A fresh Claude Code session (2.1.358, `-p`) | Loads all 5 rules files. Asked to test the checkout with Excel test cases and Playwright installed, it chose Testing Mode and declined to write Playwright scripts |
| Independent scenario review (12 requests, A–L, documentation only) | 3 P1, 8 P2 and 6 P3 problems found; all fixed (below) |

**Scenario review.** An independent reviewer traced 12 requests through the files, by reading only:
- testing with Excel test cases and Playwright installed;
- regression with issue-list updates;
- converting test cases into Playwright scripts, and BDD generation;
- a failing Cypress suite;
- running the smoke specs;
- a retest with an existing memory;
- testing, then automating;
- an ambiguous request;
- no browser tool;
- two applications in one workspace;
- a strategy that recommends automation.

**No testing was performed.** The problems and the fixes:

| Problem | Fix |
|---|---|
| **P1:** the project's installed Playwright counted as a Testing Mode tool. Agent tool lines said "the session's browser tool or the project's automation", and "never saved" allowed unsaved inline code | In Testing Mode the UI is driven only by the session's browser or device tool, and no automation code is written, saved or not (an inline `node -e` included). The tool lines of 8 agents limit the project's automation to Automation Execution Mode. Readiness reports UI checks Blocked without a browser tool. A validator check guards this |
| **P1:** qa-lead's agreement could stand in for the user's request to quarantine, disable or change tests | Those need the user's request; qa-lead's agreement is an extra check (`testing-modes §4`, sdet's approval line) |
| **P1:** the memory and the evidence of two applications in one workspace could mix | Existing history is reused only for the same project. A project is one application with its own issue list. Several applications in one workspace each get a project ID and the evidence root `SQA-Evidence/<project-id>/`; file names are unchanged |
| Two runs on the same day overwrote each other's run files | Task IDs start with the run ID, which holds the project ID, the date and a sequence. The previous `run-context.md` and run board are kept under `artifacts/runs/<run ID>/` |
| The memory was written before the qa-lead review, by two possible writers | The coordinator alone writes it, at run close after the review. qa-reporting-agent provides the run summary |
| qa-regression-testing appended to the history in every agent that preloads it | Only when working alone; in a team run the coordinator saves it |
| An agent started without a brief had no memory writer | It saves its run itself, or reports NOT SAVED |
| sdet's Done-when demanded a test run in Code Generation Mode | Run only when the request includes running; otherwise validated without running |
| Code generation went through the testing strategy, minimum depth and accounts | Code Generation and Review follow `testing-modes §3` and §4. The coordinator's step 2 and essentials apply only to tests that run. The reviewer suggested a CLAUDE.md edit; it was made in the coordinator instead |
| "Find out why it fails" could authorise script edits | Diagnosis is read-only plus reproduction runs. Edits need a fix or improve request |
| A code review joined Execution Mode on its own | It is recommended in the report instead |
| P3 wording | <ul><li>a framework the user named needs no second approval;</li><li>BDD scenarios are tagged with the TC ID;</li><li>checks executed earlier in the same request count as named;</li><li>API test collections count as automation code, while running a collection's requests does not;</li><li>a route for designing regression coverage without executing it;</li><li>mode qualifiers in test-architect's and qa-cross-browser-agent's Team lines</li></ul> |
