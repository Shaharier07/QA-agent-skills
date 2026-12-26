# QA agent system: audit and proposed reorganisation

**Status:** Stages A and B (audit and design), for approval.
- No file has been moved, renamed or deleted.
- Stage C (implementation) starts only after you approve the decisions in §5.

## 0. Starting point
- **Contents:** 33 agents, 26 skills and 4 rules files.
- **Shared rules:** they live in `.claude/rules/`. `.claude/CLAUDE.md` makes a normal session act as the coordinator.
- **Agent format:** every agent uses the same 10 sections, from 1 Agent Identity to 10 Handoff Protocol.
- **Validator:** 0 problems. It checks frontmatter, sections, skill mapping, cross-references, rule-section references, routing and README counts.
- **Preservation check:** no earlier instruction was lost. Every changed line is an intended edit.
- **Not committed yet:** this work and the strategist fixes are on `main` in the working tree (see decision 5).

### What Claude Code can discover (verified)
I checked each point twice: against the official docs, and with a test project run through the installed Claude Code 2.1.358.

| Location | Subfolders allowed? | Consequence |
|---|---|---|
| `.claude/agents/` | **Yes.** Scanned recursively. An agent is identified by its `name`, not its path. | Agents can move into phase folders without breaking discovery or any reference by name. |
| `.claude/skills/` | **No.** Only `.claude/skills/<skill>/SKILL.md` is found. A skill under a category folder was not discovered in the test. | Skills must stay flat. Categories live in the documentation, not in folders. |
| `.claude/rules/` | **Yes.** Recursive. Files without `paths:` load into every session at launch. | Subfolders are possible. Every rules file costs context in every session (§3.6). |

## 1. Inventory (Stage A)

### 1.1 Agents (33)
Each agent's primary responsibility comes from the ownership matrix in `qa-orchestration-coordinator`. The secondary responsibilities are what the agent also does for other phases.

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

### 1.2 Skills (26), by when they are needed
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

Every skill is used by at least one agent, and every agent's skills exist. Skills are already shared capabilities, as your point 3 asks: for example, `qa-api-integration-testing` serves 5 agents. No two skills cover the same procedure.

### 1.3 Rules
| Scope | Where | Content |
|---|---|---|
| Global (every session and agent) | `.claude/rules/universal-qa-rules.md` | Context first, no Pass without execution, coverage, validation, no duplicate issues, retesting, safety, resources, platform independence, conduct |
| Global | `.claude/rules/agent-communication-rules.md` | Activation and dispatch, workflow, levels, team rules 1–15, results path, 12-part output, terms (severity, priority, status) |
| Global | `.claude/rules/evidence-rules.md` | Issue Evidence Workflow, Excel and Drive, Reference column rule, minimum bug content, non-visual evidence |
| Global | `.claude/rules/quality-gates.md` | Confirmed bug, test result, task completion, enforcement, release readiness |
| Agent-specific (local) | §6 *Testing and Analysis Rules* in each agent file | That agent's own rules; loaded only when the agent runs |
| Skill-specific (local) | Each skill's rules section | That procedure's rules |

## 2. Findings (Stage A)

### 2.1 Duplicate or overlapping responsibilities
No two agents duplicate each other. Each overlap below is split, and each agent's *Does not do* list names the owner.

| Overlap | How it is split |
|---|---|
| qa-manager ↔ qa-lead: both review findings, conflicts and readiness | **Not clean enough for your point 2.** The manager currently decides conflicting findings and challenges unsupported findings, which are day-to-day quality decisions. Proposed fix in §3.4. |
| qa-test-analyst ↔ qa-edge-case-agent | Design (field boundaries) belongs to the analyst; execution of scenario-level edge cases belongs to the edge-case agent. |
| qa-api-testing-agent ↔ qa-security-testing-agent | The API agent checks per-endpoint 401/403; the security agent checks role access, IDOR and escalation. |
| react-integration-agent ↔ qa-database-validation-agent | Persistence seen through the app belongs to integration; with database access, storage checks belong to database validation. |
| calculation-logic-agent ↔ react-integration-agent | Calculation decides whether a figure is correct; integration decides whether it propagated. |
| responsive-theme-agent ↔ rtl-localization-agent ↔ qa-accessibility-agent | Responsive-theme covers the default language; RTL covers other languages; accessibility covers default-theme contrast. |
| qa-failure-triage-agent ↔ sdet-automation-engineer | The SDET does the first pass and stabilises tests; triage diagnoses unexplained, bulk and flaky failures. |
| qa-reporting-agent ↔ bug-reporting-agent | Reporting merges report entries; bug reporting owns issue-record dedupe. |
| qa-performance-agent ↔ react-integration-agent | Performance covers the cost of duplicate requests; integration covers their behaviour. |

Six agents were proposed in the earlier task and judged duplicates; they were not created:
- requirement review and test-case generation → qa-test-analyst;
- failure analysis and flaky analysis → qa-failure-triage-agent;
- release quality → qa-manager and qa-lead with `quality-gates §5`;
- risk analysis → test-architect and qa-regression-impact-agent.

Only `automation-code-review-agent` was missing, and it was added.

### 2.2 Names in your proposed phases that are skills, not agents
Your phase lists mix agents and skills. Nothing needs to be created: an existing agent runs each of these skills.

| In your list | What it is | Run by |
|---|---|---|
| QA CPU Resource Guard | skill `qa-cpu-resource-guard` | coordinator (run limit), and every agent that starts browsers or workers |
| QA Autonomous Exploratory Testing Agent | skill `qa-autonomous-exploratory-testing`; the agent is `qa-exploratory-testing-agent` | qa-exploratory-testing-agent |
| QA Screenshot Annotation / Drive Evidence / Evidence Naming Skill | skills | every agent that finds issues; checked by qa-evidence-validation-agent |
| QA Test Coverage Analysis / Page Action Coverage Skill | skills | qa-coverage-audit-agent, qa-exploratory-testing-agent, qa-engineer |
| QA Failure Root Cause Analysis / Issue Management Skill | skills | qa-failure-triage-agent, bug-reporting-agent |
| QA Regression Testing Agent | skill `qa-regression-testing`, no agent | qa-regression-impact-agent (scope), qa-retest-validation-agent (retests), qa-engineer and sdet (execution) |
| QA Theme Testing Agent | skill `qa-theme-testing`, no agent | responsive-theme-agent |

### 2.3 Placements I would change in your phase list
Your note allows reassignment where an agent's real function requires it.

| Agent | Your phase | Proposed | Reason |
|---|---|---|---|
| qa-api-testing-agent, qa-accessibility-agent | 02 Planning & design | Execution | They execute tests. Their *requirements* are defined in planning by qa-test-analyst and the strategist. |
| qa-security-testing-agent | 03 Readiness | Execution | It executes security tests. Readiness only records the authorised security scope. |
| qa-database-validation-agent | 03 Readiness | Execution | It verifies persistence around tests. Database *access* readiness is checked by qa-environment-readiness-agent. |
| qa-checker | 04 Execution | Evidence & quality validation | It independently re-verifies other agents' results; it is not a first-line tester. |
| calculation-logic-agent | 06 Defect management | Execution | It is the oracle for computed figures and finds the defects; it does not manage them. |
| qa-performance-agent, qa-visual-regression-agent | 07 / 04 | Specialist testing (option A) or as in your list (option B) | See decision 1. |
| sdet-automation-engineer, automation-code-review-agent | not listed | Execution / quality validation | Automation and its review. |

### 2.4 Missing capabilities
| Gap | Impact | Proposal |
|---|---|---|
| **Entry and exit criteria per phase** | `quality-gates.md` defines bug, result, task and release gates, but not when a phase may start or end | Add `quality-gates §6` (§3.5) |
| **Change-type routing** (API-only, UI, database, authentication…) | The routing table is organised by request, not by what changed | Add a change-type table to the coordinator (§3.3) |
| **Approval checkpoints** | Authorisations exist; *when to ask the QA Lead* is not defined for agents | Add one shared rule plus a line in each agent's §10 (§3.4) |
| **Native mobile and desktop methods** in 5 skills (accessibility, cross-browser, visual regression, performance, page-action coverage) | The agents carry "Other platforms" notes, but the skills' procedures are web-centric | Recommended follow-up, not in this reorganisation |
| **Load and stress testing** | Deliberately not owned (`universal-qa-rules §7`); recorded as a Gap by the strategist | No change |
| **Validator lives outside the repo** | It is lost when the scratch folder is cleared | Commit it as `scripts/validate_qa_system.py` (§3.7) |

### 2.5 Conflicts between rules (found and resolved, nothing removed)
| Conflict | Resolution |
|---|---|
| Missing tool → *Not Executed* (accessibility and cross-browser skills and agents) vs *Blocked* (`universal-qa-rules §9`) | Changed to Blocked, as the rule says. Not Executed stays for items skipped on purpose. |
| Load testing worded three ways ("none" vs "unless a dedicated, authorised load test") | One wording in `universal-qa-rules §7`: never by this team; a dedicated load test needs your authorisation and its own plan and tool; light concurrency only when authorised. |
| Severity disagreements "go to qa-lead" vs rule 14 (qa-manager) | Aligned to rule 14 for now. §3.4 proposes making it a QA Lead decision, as your point 2 asks. |
| One scale for severity and priority | Separate scales: severity Critical–Low, priority P1–P4 (`agent-communication-rules §8`). |
| Triage "9 categories" vs the *Unknown – insufficient evidence* outcome | The categories stay; Unknown is an outcome, never a bug. |
| Hardcoded roles "anonymous, Admin, Vendor" in qa-page-action-coverage | "The roles the project has (e.g. …)". |

## 3. Proposed architecture (Stage B)

### 3.1 Directory structure
**Agents move into phase folders** (option A, recommended). Agent names and file names do not change; only the folder changes.

```
.claude/
├── CLAUDE.md
├── agents/
│   ├── orchestration/                qa-orchestration-coordinator
│   ├── 01-strategy/                  project-context-analyzer, test-architect, qa-manager, qa-lead
│   ├── 02-test-planning/             qa-test-planning-agent, qa-test-analyst, qa-test-data-agent
│   ├── 03-readiness/                 qa-environment-readiness-agent
│   ├── 04-functional-execution/      qa-engineer, qa-exploratory-testing-agent, qa-api-testing-agent,
│   │                                 calculation-logic-agent, react-integration-agent,
│   │                                 qa-database-validation-agent, qa-edge-case-agent, sdet-automation-engineer
│   ├── 05-specialist-testing/        qa-security-testing-agent, qa-accessibility-agent, qa-cross-browser-agent,
│   │                                 responsive-theme-agent, rtl-localization-agent,
│   │                                 qa-visual-regression-agent, qa-performance-agent
│   ├── 06-evidence-validation/       qa-evidence-validation-agent, qa-checker, automation-code-review-agent
│   ├── 07-defect-triage/             qa-failure-triage-agent, bug-reporting-agent
│   ├── 08-regression-retesting/      qa-regression-impact-agent, qa-retest-validation-agent
│   └── 09-release-readiness/         qa-coverage-audit-agent, qa-reporting-agent
├── skills/                           unchanged: 26 flat folders (category folders would break discovery)
└── rules/                            unchanged: 4 files (see §3.6)
docs/                                 new: the 5 architecture documents (§3.7)
scripts/validate_qa_system.py         new: the validator
README.md                             updated
```

Option A follows the 9-phase list from your second message: 07 Defect Triage & RCA, 08 Regression & Retesting, 09 Final QA Audit & Release Readiness. Option B is the 8 folders of your spec. In option B:
- folders 04 and 05 merge into `04-test-execution`;
- qa-performance-agent goes to `07-regression-performance`.

A folder is an agent's **home**, not the only phase it works in. For example, qa-lead plans in phase 01 and reviews in phase 09.

### 3.2 Execution sequence
Phases are a reference order. The coordinator runs only the phases and agents a task needs (`agent-communication-rules §1`). A single retest skips phases 01–05.

```mermaid
flowchart TD
    U[User request] --> C{{qa-orchestration-coordinator<br/>hero → Testing Strategy Report → routing}}
    C --> P1[01 Strategy<br/>context ∥ readiness pre-check → test-architect → qa-manager approval]
    P1 --> P2[02 Planning & design<br/>planning → test-analyst ∥ test-data]
    P2 --> P3[03 Readiness gate<br/>environment, data, authorisations]
    P3 --> P4[04 Functional execution<br/>agents in parallel per module]
    P3 --> P5[05 Specialist testing<br/>parallel within CPU limit; performance alone]
    P4 --> P6[06 Evidence & quality validation<br/>evidence pass 1 · qa-checker]
    P5 --> P6
    P6 --> P7[07 Defect triage & RCA<br/>triage → bug-reporting → evidence pass 2]
    P7 --> P8[08 Regression & retesting<br/>impact → retests first → regression]
    P8 --> P9[09 Release readiness<br/>coverage audit → report → qa-lead recommendation → qa-manager assessment]
    P8 -. fix build .-> P4
```

| Runs in parallel | Always sequential |
|---|---|
| Context analysis and the readiness pre-check | Strategy → plan → test cases |
| Execution agents on different modules or reserved data | Readiness before any execution |
| Specialists on different pages, within the CPU limit | Tests that change shared settings |
| Evidence pass 1 per finding | qa-performance-agent (alone on the machine) |
| | Database before/after queries around the action |
| | Writes to the issue list (one writer) |
| | Retests before regression |

### 3.3 Change-type routing (new coordinator table)
| What changed | Agents, in order (`∥` = parallel) |
|---|---|
| API only | qa-regression-impact-agent → qa-api-testing-agent (+ react-integration-agent when a UI uses the endpoint, + qa-security-testing-agent when its auth changed) |
| UI only | qa-regression-impact-agent → qa-engineer → responsive-theme-agent ∥ qa-visual-regression-agent (+ cross-browser, accessibility, RTL where the project supports them and the change touches them) |
| Database or schema | qa-regression-impact-agent → qa-test-data-agent → qa-database-validation-agent → react-integration-agent (+ calculation-logic-agent for stored figures) |
| Authentication or permissions | qa-regression-impact-agent → qa-security-testing-agent → qa-api-testing-agent (per-endpoint auth) → regression of login and role flows |
| Calculation or business rule | calculation-logic-agent → qa-edge-case-agent → regression of the affected flows |
| Translations or locale | rtl-localization-agent |
| Framework or dependency upgrade | qa-regression-impact-agent → broad regression ∥ qa-visual-regression-agent ∥ qa-cross-browser-agent |

### 3.4 Approval checkpoints, and QA Manager vs QA Lead (your point 2)
| Decision | QA Manager: process, resources, governance | QA Lead: daily execution, priorities, quality decisions |
|---|---|---|
| Objectives, scope, entry and exit criteria | **approves** (full cycles) | proposes |
| Capacity: parallel agents, time box | **decides** | requests |
| Tasks, assignments, priorities, re-assignment | informed | **decides** |
| Deviation from the brief (extra supporting agent, re-order, cutting an item) | informed when it changes scope or date | **approves** |
| Conflicting findings (result, cause, severity) | escalation only (scope, release or governance impact) | **decides**, after qa-checker re-execution when evidence conflicts |
| Unsupported findings (claim without the required evidence) | — | **sends back** |
| Developer handover | — | **approves** |
| Release readiness | **assesses and signs off** (risk acceptance) | **recommends**, gate by gate |
| Process changes, standards | **approves** | proposes |

**Your authorisations stay with you**, recorded in `run-context.md`:
- production writes;
- issue-list updates;
- shared settings;
- security scope;
- database access;
- light concurrency;
- Drive sharing.

Neither the QA Lead nor the QA Manager can grant them.

**What changes:**
- rule 14 and `quality-gates §4`: conflicts and unsupported findings move to qa-lead; qa-manager handles escalations;
- qa-manager §2 and qa-lead §2: updated to match the table;
- a new team rule 16, **Approval checkpoints**: an agent stops an item and returns it as *Awaiting approval (qa-lead)* before it:
  - goes outside its brief;
  - cuts or skips an assigned item;
  - changes another agent's severity or verdict;
  - repeats a data-changing step.

  The coordinator routes the request; agents still never call each other;
- each agent's §10 gains one line, **Ask qa-lead before:**, listing only that agent's specific cases.

### 3.5 Entry and exit criteria (new `quality-gates §6`)
| Phase | Entry | Exit |
|---|---|---|
| 01 Strategy | Request understood; essentials asked | Testing Strategy Report; full cycle: approved by qa-manager |
| 02 Planning & design | Strategy Report (or short form) | Plan, test cases without duplicates, data reserved |
| 03 Readiness | Plan | Ready, or Partially Ready with named limits; authorisations recorded |
| 04–05 Execution | Readiness exit | Every assigned item Pass / Fail / Blocked / Not Executed with reason (`§2`) |
| 06 Evidence & quality | Findings with evidence | Evidence pass 1 done; qa-checker sample verified |
| 07 Defect triage | Validated findings | Every confirmed bug registered with evidence status; unclear causes triaged |
| 08 Regression & retesting | Fix build or change | Retest verdicts; selected regression scope executed |
| 09 Release readiness | All the above, or their gaps named | `quality-gates §5` assessment |

### 3.6 Rules organisation
- **Recommended: keep the 4 files flat**, with their current names. The 5 subfolders in your spec would each hold one file, and every rule is cited by file name (`evidence-rules §1`), so folders add nothing.
- **Agent-specific rules stay in each agent's §6**, not in `rules/agent-specific/`. A rules file without `paths:` loads into *every* session, so moving 33 agents' local rules there would load all of them into every conversation. In each agent file they load only when that agent runs.
- **If you prefer folders:**
  - `rules/global/universal-qa-rules.md`;
  - `rules/communication/agent-communication-rules.md`;
  - `rules/evidence/evidence-rules.md`;
  - `rules/quality-gates/quality-gates.md`.

  Discovery still works, and 3 path references change.

### 3.7 Documentation
Documentation describes; it is never a second source of rules. Each document cites the normative file and section, and the validator checks every name and reference in it.

| File | Content | Source of truth |
|---|---|---|
| `README.md` (root) | Directory overview, how to invoke agents and skills, recommended workflow, links | — |
| `docs/QA-AGENT-ARCHITECTURE.md` | Architecture, phases, responsibilities, dependencies (Mermaid) | coordinator ownership matrix |
| `docs/QA-EXECUTION-WORKFLOW.md` | STLC sequence, parallel vs sequential, conditional and change-type execution (Mermaid) | coordinator routing, strategist |
| `docs/AGENT-SKILL-MAPPING.md` | For every agent: responsibility, skills, inputs, outputs, upstream, downstream, priority, parallel compatibility. For every skill: purpose, when, inputs, outputs, dependencies, parallel use | **generated** from agent frontmatter and §4/§9/§10 by the validator script, so it cannot drift |
| `docs/QA-QUALITY-GATES.md` | Entry, exit and release criteria explained with a diagram | `rules/quality-gates.md` |
| `docs/QA-ORCHESTRATION-GUIDE.md` | How the coordinator works, delegation, failure handling, approval checkpoints | coordinator, `agent-communication-rules` |

### 3.8 Implementation (Stage C) and validation (Stage D)
1. **Checkpoint:** commit the current state on a new branch (decision 5), so every later step can be rolled back.
2. **Move the agents with `git mv`**, keeping history, into the approved folders. Update the 2 path references to the coordinator file (`CLAUDE.md`, `agent-communication-rules §1`).
3. **Lead and Manager split:**
   - rule 14 and the new rule 16;
   - `quality-gates §4` and the new §6;
   - qa-manager and qa-lead §2;
   - one *Ask qa-lead before* line per agent.
4. **Coordinator:** the change-type routing table, plus a phase column in the ownership matrix.
5. **Hero §5:** align the skill inventory groups to the categories in §1.2. Skill folders and names do not change.
6. **Docs and validator:** write the 5 docs and the README. Commit the validator as `scripts/validate_qa_system.py`, extended to:
   - walk agent subfolders;
   - generate and check the mapping document;
   - check the docs' references.
7. **Stage D:**
   - the validator reports 0 problems;
   - the preservation check shows no capability lost;
   - Claude Code discovers all 33 agents in their folders and all 26 skills;
   - scenario simulations A–F from the earlier task run on the final layout: e-commerce, Laravel API, mobile, regression, flaky automation, and an existing issue list.
8. **Ask you before committing.**

## 4. Not changed
- Every agent name and file name.
- Every skill name and folder.
- The rules file names.
- Evidence naming and the Reference column rule.
- The hero as the first skill.
- The coordinator as the only dispatcher.

No agent, skill or rule is deleted.

## 5. Decisions needed
1. **Agent folders:**
   - **A** (recommended): the 9 phase folders in §3.1;
   - **B:** the 8 folders of your spec;
   - **C:** keep the folder flat and group the agents in the docs only.
2. **Rules:**
   - keep the 4 files flat (recommended);
   - or move them into subfolders.
3. **Conflicting findings and unsupported findings:**
   - qa-lead decides, and qa-manager handles escalations (recommended, your point 2);
   - or they stay with qa-manager.
4. **Docs location:** `docs/` at the repository root (recommended, so `.claude/` stays small when copied into projects).
5. **Checkpoint commit** of the current work on a new branch before Stage C (recommended).
