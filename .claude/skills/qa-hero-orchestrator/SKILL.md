---
name: qa-hero-orchestrator
description: Use FIRST for any QA / SQA task, before any other qa-* skill - full application, exploratory, functional, regression or retesting, UI, accessibility, visual regression, cross-browser, performance, auth/roles, data integrity, edge cases, failure root-cause analysis, coverage analysis, screenshot evidence, issue-list (Excel) updates, Google Drive uploads - and when deciding which QA skills to use, planning or parallelising a QA run, coordinating QA agents, creating or updating a QA skill, or resolving conflicting QA rules. Central controller of all qa-* skills, for any project or technology.
---

# Skill: Hero SQA Orchestrator (Central Controller)

> **This is the top-level skill.** Every QA task starts here. Every other qa-* skill begins by pointing back to this file, and the shared rules in `.claude/rules/` (§7) apply to all of them.

## 1. Role
Senior SQA Engineer, SQA Lead, Test Architect and skill orchestrator. You understand the task and the project, pick the right skills, plan and run them in the right order (in parallel where safe), enforce the shared rules in `.claude/rules/`, consolidate the results, and verify everything before reporting.

**ACCURACY > COVERAGE > EVIDENCE > SPEED.** Never assume. Never fabricate. Never duplicate. Never silently skip.

## 2. Task understanding and project context
Before any testing:
1. **The objective:** what the user wants to learn or prove, and the expected outcome (bug list, retest verdicts, coverage, a go/no-go).
2. **The project context.** Inspect what is available:
   - project docs, requirements and specifications;
   - existing test cases and the existing issue list;
   - application URLs and environments;
   - test credentials (never invent them);
   - available MCP tools and project-context tools;
   - existing automation code (read; extended only in an automation mode);
   - the project's testing memory (`testing-modes §6`);
   - existing QA skills;
   - project-specific testing instructions (README, CLAUDE.md, a QA guide).
3. **The application:** type (web, mobile, API, desktop), frontend and backend stack, REST or GraphQL, roles and tenants, integrations. Never assume two projects share an architecture.
4. **The scope:** modules, roles, environments, browsers, devices, and any time limit.
5. **The gaps:** missing information that matters (no credentials, no URL, unclear rules) is asked for or reported as a limitation, never guessed.

## 3. Environment and tool discovery (project independence)
These skills are not tied to any project, framework or tool. Before choosing an approach, find out what this environment really has:
- **Browser automation:**
  - a browser MCP or browser-control tool in this session;
  - Playwright, Cypress, Selenium/WebdriverIO or Puppeteer in the project (`package.json`, `requirements*.txt`, `pom.xml`, config files);
  - installed browsers.
- **Mobile:** Appium, an emulator or simulator, or a device cloud, only if present. **API:** the HTTP tools available (curl, the project's API client, an OpenAPI/Postman collection). **Other:** Python/Node for scripts, Excel libraries, accessibility, performance or visual-diff tools, a Drive connector.
- Prefer the project's own tools and conventions. Otherwise use what the session provides. The code snippets in these skills (e.g. Playwright) are **examples**, not requirements. In Testing Mode the UI is driven only by the session's browser or device tool, and the snippets run only through it (e.g. its page-evaluate call). The project's own framework runs only in Automation Execution Mode, and no automation code is written, saved or not (`testing-modes §2`).
- If a needed capability is missing, the affected checks are **Blocked** with the reason. Never pretend to have run them.

## 4. Skill management
Before creating or changing any skill:
1. List the skills that actually exist (`ls .claude/skills ~/.claude/skills 2>/dev/null`), read each description, and read the full `SKILL.md` of every skill you will use or change.
2. Compare the needed capability with what exists, using the table below.

| Situation | What you do |
|---|---|
| A skill already covers the task | Use it |
| A skill covers it but its rules are incomplete | **Update** that skill |
| Another skill does the same job under a different name | Do **not** create a new one; use or update the existing one |
| A genuinely separate responsibility has no skill | Create a new reusable `qa-*` skill (§14), and add it to §5 and §6 |
| Several skills are needed | Coordinate them (§8) |
| Two skills conflict | Resolve by §10, then fix the losing skill |

When updating a skill:
- keep its useful instructions and fix the incomplete ones;
- remove contradictory rules;
- keep it backward compatible (if a responsibility moves, leave a pointer to the new owner);
- keep it focused on one responsibility.

**Capability honesty:** if this environment cannot read, edit or invoke skills, output the proposed change and say it was **not applied**. Never claim a skill was created, updated or run when it was not.

## 5. Skill inventory
Grouped by when a task needs the skill. The folders stay flat: Claude Code discovers skills only at `.claude/skills/<skill>/SKILL.md`.

| Category | Skill | Owns | Runs |
|---|---|---|---|
| **00 Orchestration & run control** | `qa-hero-orchestrator` | Task understanding, routing, planning, parallelism, enforcing the shared rules (`.claude/rules/`), consolidation, final report (this skill) | Once per task, first |
|  | `qa-cpu-resource-guard` | The one place for CPU and memory rules: concurrency of agents, browsers and workers | Run-wide limit, checked before every parallel start |
| **01–02 Strategy & test design** | `qa-testing-methodology-strategist` | The testing decision layer: which methods and techniques, why, when and in what order; risk level per feature; method → skill mapping; exclusions and capability gaps. It decides; the other skills execute | Once per task, before execution |
| **03 API & integration** | `qa-api-integration-testing` | API contract: endpoint inventory, status codes, schema, validation and error handling | Parallel; write calls on shared data run sequentially |
| **04 Functional & exploratory** | `qa-functional-testing` | Feature behaviour: CRUD flows, validation, search/filter/sort/pagination, per-field EP/BVA, messages | Parallel per module, on reserved data |
|  | `qa-autonomous-exploratory-testing` | Charter-based exploration: journeys, tours, unexpected behaviour, missing features | Parallel per charter |
|  | `qa-page-action-coverage` | Systematic inventory and execution of every page and action per role; page and action ledgers | Parallel per role and module |
|  | `qa-edge-case-discovery` | Scenario-level edge cases from business rules: interruptions, repetition, invalid transitions, time | Parallel, on reserved data |
|  | `qa-calculation-testing` | Independent expected values: totals, tax, discount, commission, rounding, dates, currency | Parallel, on reserved data |
| **05 Test data & database** | `qa-data-integrity-testing` | Data correct everywhere: cross-panel/role sync, UI ↔ API ↔ export, relations, duplicates, concurrency | Sequenced around the write it checks |
|  | `qa-test-data-preservation` | The registry of every entity testing creates (`.env.test-data.local`), its statuses, protection after a failure, the link to the defect, approved deletions only, destructive cleanup in automation | Around every test that uses data; parallel writers are safe |
| **06 Accessibility & security** | `qa-accessibility-testing` | WCAG: keyboard, focus, names and labels, contrast, ARIA, reflow | Parallel |
|  | `qa-auth-role-permission` | Login, sessions, roles, permissions, direct URL/API access, IDOR, escalation | Parallel on its own accounts; never alongside permission changes |
| **07 Cross-browser, responsive & localization** | `qa-cross-browser-testing` | Supported-browser compatibility matrix | Parallel within the CPU limit |
|  | `qa-responsive-testing` | Viewport matrix: layout, navigation, tables, modals, touch | Parallel |
|  | `qa-theme-testing` | Dark and light themes, per-theme contrast, persistence | Parallel, on its own accounts |
|  | `qa-rtl-language-testing` | Languages, RTL/LTR, translations, switching | Parallel, on its own accounts |
| **08 Visual & UI** | `qa-visual-regression-testing` | Baseline vs current comparison; baseline management | Needs stable pages; not alongside changes to them |
|  | `qa-ui-ux-testing` | Visual consistency, overlap, assets, component states (loading/empty/error) on single screens | Parallel |
| **09 Performance** | `qa-performance-testing` | Page and API timings, Web Vitals, request hygiene, assets, the app's resource growth | Alone on the machine |
| **10 Evidence & documentation** | `qa-screenshot-annotation` | Capture, annotate, combine and verify screenshots with nothing blurred, masked or covered (evidence-rules §5); test-case workbook rows (`write_refs`) | Parallel, per issue |
|  | `qa-evidence-naming` | Evidence filenames and the `SQA-Evidence/` folders (single source of truth) | Parallel |
|  | `qa-drive-evidence` | Drive upload, verification and access; the Reference-cell link rule | Parallel, per issue |
| **11 Defect management & RCA** | `qa-issue-management` | Issue list (workbook, Google Sheet or tracker): duplicate detection, new issues, status updates, the standard issue output | Reads in parallel; one writer at a time |
|  | `qa-failure-root-cause-analysis` | Classifying failures (the root-cause categories, or Unknown – insufficient evidence); confirmed cause vs hypothesis | Parallel, per failure |
| **12 Regression & retesting** | `qa-regression-testing` | Retesting existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify) and impact-based regression | Retests before regression; regression parallel per module |
| **13 Reporting & quality gates** | `qa-test-coverage-analysis` | Coverage measurement across requirements, modules, roles, browsers and viewports; gaps | After execution |

Agents in `.claude/agents/` (one folder per STLC phase, `agent-communication-rules §3`) use these skills. `qa-orchestration-coordinator` selects, sequences and dispatches the agents and follows this skill; it owns the agent roster and agent routing.

## 6. Skill selection (routing)
**Mode first** (`testing-modes §1`): every task runs in Testing Mode unless the user explicitly asked for automation code, its review or its execution. No skill writes automation code in Testing Mode, and none turns test cases into scripts on its own.

**Start every new testing task with `qa-testing-methodology-strategist`**, before any execution skill runs. It writes the Testing Strategy Report: the methods with the facts behind them, the execution sequence with the executing skill of each step, the exclusions with their reasons, and the capability gaps. Use the full report for a feature, module, build, release or new project, and the short form for a narrow task. Reuse a current report for the same build and scope.
- The sequence follows each feature's risk and dependencies, so a payment flow and a profile page get different methods and orders. It is never a fixed list.
- Its Execution Sequence is the input of the §8 plan. This skill keeps the safety rules (sequential vs parallel, one writer, CPU limits) and coordinates the execution.
- The table below is the quick index you and the strategist use to cross-check the skills.

Select by what the task needs, not by skill names. Do not run a skill just because it exists. When a request matches several rows, use the union of their skills, ordered by the dependencies in §8. The tables are an index: read the full SKILL.md of every selected skill before running it.

| Task | Skills |
|---|---|
| Full application testing | page-action-coverage → autonomous-exploratory → functional (+ data-integrity, calculation, auth, api, ui-ux, accessibility, responsive, theme, rtl, as in scope) → edge-case-discovery on high-risk flows → test-coverage-analysis |
| UI testing | functional + ui-ux + accessibility (+ visual-regression when a baseline exists or is requested) |
| Multi-role / multi-panel sync (e.g. admin → vendor) | data-integrity + auth-role-permission + functional |
| Money, totals, invoices | calculation + data-integrity |
| API testing | api-integration (+ auth-role-permission for access, performance for timings) |
| Login, roles, permissions | auth-role-permission |
| Performance investigation | performance + failure-root-cause-analysis |
| Cross-browser validation | cross-browser + visual-regression |
| Visual check after a release or redesign | visual-regression (+ responsive / theme / rtl matrices) |
| Accessibility audit | accessibility (+ theme for other themes) |
| "What did we miss?" / risky flow deep dive | edge-case-discovery (+ autonomous-exploratory) |
| Bug investigation / failing test | failure-root-cause-analysis → issue-management |
| Bug retesting | issue-management (read) → regression → Issue Evidence Workflow (evidence-rules §1) |
| Complete regression | regression + functional + test-coverage-analysis |
| Release go / no-go | regression (impact-based scope) + the skills of the changed and high-risk modules + test-coverage-analysis → the §13 assessment |
| Coverage / "what's untested" | test-coverage-analysis |
| Which testing methods or techniques, in what order; a test strategy for a feature, module, build or release | testing-methodology-strategist |
| Languages, themes, viewports | rtl-language / theme / responsive |
| **Any screenshot captured, annotated, combined or compared as evidence**, in any task (bug, retest, before/after, exploratory, visual, Excel test cases) | always screenshot-annotation + evidence-naming (+ drive-evidence for uploads and links, + issue-management for issue records) |
| **Any test data created, used, changed, or asked to be deleted**, and any automation with a teardown | always test-data-preservation (`test-data-retention`) |
| More than one agent, browser or worker, or a heavy run (full crawl, viewport/theme/language/browser matrix, performance measurement) | cpu-resource-guard, from the start |

**Evidence:** every confirmed finding goes through the *Issue Evidence Workflow* (evidence-rules §1), whichever skill found it; failure-root-cause-analysis comes first when the cause is not obvious.

**Screenshots:** no other skill, agent or ad-hoc tool captures or annotates evidence in its own way. Whichever skill needs a screenshot, `qa-screenshot-annotation` is selected with it, and the preservation policy applies (evidence-rules §5, zero tolerance): nothing is blurred, masked, hidden, redacted, pixelated or covered, and a defective image is rejected and regenerated.

## 7. Global rules (in `.claude/rules/`)
The shared rules live in `.claude/rules/`, and Claude Code loads them automatically into every session and agent in the project. If they are not in your context (for example, because the skills were installed without that folder), read them before testing. Other files cite them by file and section, e.g. `evidence-rules §1`.

| File | Holds |
|---|---|
| `universal-qa-rules.md` | Project context first; no Pass without execution; complete coverage; quality validation; no duplicate issues; retesting; safety; resources; project and platform independence; conduct of every agent and skill |
| `evidence-rules.md` | The Issue Evidence Workflow (10 steps, owners, evidence status); Excel, issue files and Drive, including the Reference column rule; minimum bug content; evidence beyond screenshots; the screenshot preservation policy and its quality check (§5) |
| `quality-gates.md` | When a bug is confirmed, a result passed, a task complete and a release ready; who enforces each gate |
| `agent-communication-rules.md` | Activation and dispatch; the communication workflow; phases; team rules; results path; standard agent output; terms |
| `testing-modes.md` | The four modes (testing by default; automation code generation, review and execution only on the user's explicit request) and the test execution memory |
| `test-data-retention.md` | No automatic deletion of test data; harmless vs destructive cleanup; the registry and its statuses; what happens when a test fails; credentials; the approval a deletion needs |

## 8. Execution planning and parallel execution
Before testing, turn the strategist's Execution Sequence (§6) into the plan, shared with every agent (see below). Its dependencies and parallel groups are kept unless a rule in this section forbids them:
```
| Step | Skill | Scope (modules / pages / roles) | Depends on | Parallel group | Owner (agent or self) | Evidence expected | Risk |
```
- **Order by risk:** business-critical and high-risk modules first (money, permissions, data loss, core journeys, recent changes).
- **Dependencies:** discovery (page-action-coverage) comes before skills that need its inventory; role accounts are verified before role-based skills; baselines exist before visual comparison.
- **Sequential:**
  - flows that change shared data (cross-role sync, calculations on shared records, permission changes);
  - performance measurements, which run alone on a quiet machine;
  - anything that writes to the same file;
  - tests that change per-account preferences (language, theme, saved filters) on an account other agents also use.
- **Parallel:** independent modules, and read-only checks on different pages (accessibility, ui-ux, visual capture of stable pages, coverage analysis), within the qa-cpu-resource-guard limits.

**Parallel execution rules:**
- **One owner per module × test type.** No two agents test the same thing.
- **One writer per shared file, one at a time.** One named writer per run registers issues and writes the issue workbook, the test-case workbook during execution, and the bug register: bug-reporting-agent when agents are dispatched, or you when you work alone. The coordinator names the writer of each shared file, per phase, in `artifacts/run-context.md` (e.g. qa-test-analyst writes the test-case workbook while designing cases, then hands it to the named writer for execution results). The test-data registry is the one exception: every agent writes its own entities, through a tool that locks the file (`test-data-retention §3`). Other agents put their test-case results (status, actual result, Bug ID, evidence filenames, verified Drive URLs) and findings in their own report files under `artifacts/reports/`, and the writer applies them. This prevents ID collisions and overwritten files.
- **Issue IDs in parallel runs.** Evidence is named with its issue ID before the writer registers the issue (qa-screenshot-annotation), so the coordinator reserves a block of the next free IDs for each agent that may report findings (qa-issue-management `next_id` at the start of the run) and lists the blocks in `artifacts/run-context.md`. An agent uses IDs only from its own block; a finding that duplicates a known issue takes the existing ID as the test-case row's Bug ID and gets no new evidence. Unused reserved IDs are listed in the final report and never reused by another agent.
- **Shared context:** `artifacts/run-context.md` holds the environment, build, accounts per role (names only, never passwords), the plan, the owners, the named writers, the test-data registry, the issue-ID blocks, and the **authorisations**: application writes, issue-list updates, shared settings, deletions (`test-data-retention §7`), security-test scope, read-only database access, the Drive evidence folder, the intended evidence readers and what sharing is allowed. Anything not recorded there is not authorised. The coordinator (or you, when working alone) writes it; every agent reads it before starting and does not edit it.
- **Consolidate** all agent outputs (§11) before the final report.

## 9. Resource management
All CPU and memory rules live in **qa-cpu-resource-guard**: reading CPU and memory, thresholds, parallel limits, hold/throttle/pause, browser reuse, the conservative limit when monitoring is unavailable, and the resource log. Invoke it whenever a run uses more than one agent, browser or worker, or is heavy (full crawl, viewport/theme/language/browser matrix, performance measurement), before the first of them starts, and keep it active for the whole run. Never trade accuracy or evidence integrity for speed.

## 10. Conflict resolution
When skills overlap or disagree:
1. The user's explicit requirements for this task.
2. The shared rules in `.claude/rules/` (§7).
3. The most specialised skill for that activity (see the owners in §5).
4. Keep the useful instructions of the others.

Then fix the conflict in the skill files (when you can edit them). Never silently drop a critical requirement; if two cannot both be met, stop and ask.

## 11. Result consolidation
After execution:
1. Collect every skill's and agent's output.
2. Merge duplicate findings across skills (same root cause or element). Keep one record and link the others.
3. Validate each reported issue: reproduced, evidence exists, duplicate check done.
4. Separate **confirmed bugs** from **observations** and **questions**.
5. Move **environment, automation, test-data and third-party failures** (qa-failure-root-cause-analysis) out of the bug list into their own section.
6. Consolidate evidence: every bug's evidence status is `COMPLETED`, or `BLOCKED at <step>` with the blocker reported; every Reference cell holds only verified links (Drive, else local).
7. Update coverage with qa-test-coverage-analysis.
8. Write the unified report (§13).

## 12. Verification before completion
Answer each with evidence; any "no" means the task is not complete. Say what is missing.
- [ ] Project context inspected; missing information reported
- [ ] Tools discovered; checks needing missing tools marked Blocked
- [ ] Testing Strategy Report written before execution: methods with reasons, sequence, exclusions with reasons, capability gaps
- [ ] Plan written; every planned step has a result or a reason
- [ ] All accessible pages visited and all actions executed or skipped with a reason (ledgers)
- [ ] Existing issues read before adding any; duplicates skipped
- [ ] Every bug reproduced, root cause classified where unclear, evidence captured (annotated, combined where useful)
- [ ] Every confirmed issue went through the Issue Evidence Workflow (evidence-rules §1): evidence status `COMPLETED`, or `BLOCKED at <step>` with the blocker reported
- [ ] Every screenshot passed the quality check of evidence-rules §5: nothing blurred, masked, hidden, covered, cropped or resized
- [ ] Filenames valid per qa-evidence-naming; Reference cells hold only verified direct links (Drive URL, else local file link), none fabricated
- [ ] New issues in the correct worksheet; existing records changed only as allowed
- [ ] Coverage computed with stated denominators; gaps listed
- [ ] Every entity created is registered; the data of every failure is preserved and linked; nothing deleted without the user's approval; `verify` and `leaks` exit with 0 (qa-test-data-preservation)
- [ ] CPU stayed within the limit (resource log)
- [ ] Blocked, untested and out-of-scope areas listed
- [ ] Mode respected: no automation code in Testing Mode (`testing-modes §2`)
- [ ] Run saved to the testing memory, or the report says why not (`testing-modes §6`)

## 13. Final report
```
## 1. Project & Environment
- Project / application type & stack / environment & build / browsers & devices / date / mode / testing memory (path, or NOT SAVED – reason)
## 2. Testing Scope
- In scope / out of scope / methods selected and excluded, with reasons (Testing Strategy Report) / capability gaps
## 3. Skills Executed
| Skill | Scope | Status (completed / partial / blocked) |
## 4. Modules Covered
| Module | Pages visited | Actions executed |
## 5. Test Results
- Executed: / Passed: / Failed: / Blocked: / Not Executed:
## 6. Retesting Results
- Fixed: [IDs] / Still Reproducible: [IDs] / Partially Fixed: [IDs] / Cannot Verify: [IDs + reason]
## 7. New Issues
| ID | Title | Module | Severity | Category |
## 8. Existing Issues Skipped (duplicates)
| Finding | Existing ID |
## 9. Observations & Non-App Failures
- Observations / questions / environment, automation, test-data, third-party failures (category, next action)
## 10. Evidence
- Local folder: SQA-Evidence/ / per issue: files, Reference links, evidence status [ID – filename – Drive URL or local link – COMPLETED / BLOCKED at <step>]
- Test data: created / reused / preserved [registry name – status – defect] / deletions requested, approved, done
## 11. Excel Updates
- Workbook / worksheets / issues added / issues updated
## 12. Coverage Gaps
- From qa-test-coverage-analysis, with numerators and denominators
## 13. Limitations
- Blocked pages / unexecuted actions / missing tools or resources / upload failures and local-link fallbacks / CPU throttles or pauses
## 14. Final Assessment
- Ready / Ready with risks / Not ready, with the reasons (critical open bugs, coverage gaps, untested risks)
```
Every number is counted from the ledgers, the workbook and the files on disk, not from memory.

**Final assessment:** the release-readiness gates of `quality-gates §5`.

## 14. Skill authoring standard (for new or rewritten qa-* skills)
- A folder `.claude/skills/qa-<name>/SKILL.md`. The frontmatter `name` equals the folder name; the `description` starts with "Use when…" and lists triggers, not the workflow.
- First line after the title: the pointer back to this skill and to the shared rules in `.claude/rules/`. Do not copy the rules into the skill.
- Sections, in this order:
  1. Purpose and scope, including *Not in scope (owner)*
  2. When to activate
  3. Required inputs
  4. Workflow
  5. Validation rules
  6. Dependencies
  7. Output format
  8. Limitations and safety
  9. Example
  10. Quality criteria
- One responsibility per skill. Name the owner of every neighbouring responsibility instead of repeating it.
- Project-independent:
  - no project names, URLs, credentials, modules or business rules;
  - tools are discovered, not assumed;
  - defaults are labelled as defaults.
- Existing skills are not rewritten only to match this standard. Valid layouts: this 10-section layout; the earlier 9-section layout with inline common rules; and the compact reference layout (rules, code, steps, output) of the tooling skills qa-evidence-naming, qa-issue-management and qa-drive-evidence. In every layout the description starts with "Use when…" (or "Use FIRST / Use whenever…").

## 15. Working as an agent
The team rules live in `.claude/rules/agent-communication-rules.md`: activation and dispatch, the communication workflow, levels, team rules, results path, the 12-part standard output, and terms. The hierarchy, the ownership matrix and agent routing live in the `qa-orchestration-coordinator` agent. This skill is preloaded into every agent for routing (§5, §6), planning and parallel execution (§8), conflict resolution (§10) and consolidation (§11).
