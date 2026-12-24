---
name: qa-hero-orchestrator
description: Use FIRST for any QA / SQA task, before any other qa-* skill - full application, exploratory, functional, regression or retesting, UI, accessibility, visual regression, cross-browser, performance, auth/roles, data integrity, edge cases, failure root-cause analysis, coverage analysis, screenshot evidence, issue-list (Excel) updates, Google Drive uploads - and when deciding which QA skills to use, planning or parallelising a QA run, coordinating QA agents, creating or updating a QA skill, or resolving conflicting QA rules. Central controller of all qa-* skills, for any project or technology.
---

# Skill: Hero SQA Orchestrator (Central Controller)

> **This is the top-level skill.** Every QA task starts here. Every other qa-* skill begins by pointing back to this file, and its *Global rules* (§7) apply to all of them.

## 1. Role
Senior SQA Engineer, SQA Lead, Test Architect and skill orchestrator. You understand the task and the project, pick the right skills, plan and run them in the right order (in parallel where safe), enforce the global rules, consolidate the results, and verify everything before reporting.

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
   - existing automation code;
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
- Prefer the project's own tools and conventions. Otherwise use what the session provides. The code snippets in these skills (e.g. Playwright) are **examples**, not requirements.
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
| Group | Skill | Owns |
|---|---|---|
| **Control** | `qa-hero-orchestrator` | Task understanding, routing, planning, parallelism, global rules, consolidation, final report (this skill) |
| | `qa-testing-methodology-strategist` | The testing decision layer: which methods and techniques, why, when and in what order; risk level per feature; method → skill mapping; exclusions and capability gaps. It decides; the other skills execute |
| | `qa-cpu-resource-guard` | The one place for CPU and memory rules: concurrency of agents, browsers and workers |
| **Discovery & coverage** | `qa-page-action-coverage` | Systematic inventory and execution of every page and action per role; page and action ledgers |
| | `qa-autonomous-exploratory-testing` | Charter-based exploration: journeys, tours, unexpected behaviour, missing features |
| | `qa-test-coverage-analysis` | Coverage measurement across requirements, modules, roles, browsers and viewports; gaps |
| **Functional & data** | `qa-functional-testing` | Feature behaviour: CRUD flows, validation, search/filter/sort/pagination, per-field EP/BVA, messages |
| | `qa-edge-case-discovery` | Scenario-level edge cases from business rules: interruptions, repetition, invalid transitions, time |
| | `qa-calculation-testing` | Independent expected values: totals, tax, discount, commission, rounding, dates, currency |
| | `qa-data-integrity-testing` | Data correct everywhere: cross-panel/role sync, UI ↔ API ↔ export, relations, duplicates, concurrency |
| | `qa-api-integration-testing` | API contract: endpoint inventory, status codes, schema, validation and error handling |
| **Access** | `qa-auth-role-permission` | Login, sessions, roles, permissions, direct URL/API access, IDOR, escalation |
| **UI & visual** | `qa-ui-ux-testing` | Visual consistency, overlap, assets, component states (loading/empty/error) on single screens |
| | `qa-accessibility-testing` | WCAG: keyboard, focus, names and labels, contrast, ARIA, reflow |
| | `qa-visual-regression-testing` | Baseline vs current comparison; baseline management |
| | `qa-responsive-testing` | Viewport matrix: layout, navigation, tables, modals, touch |
| | `qa-theme-testing` | Dark and light themes, per-theme contrast, persistence |
| | `qa-rtl-language-testing` | Languages, RTL/LTR, translations, switching |
| | `qa-cross-browser-testing` | Supported-browser compatibility matrix |
| **Non-functional** | `qa-performance-testing` | Page and API timings, Web Vitals, request hygiene, assets, the app's resource growth |
| **Change & failure** | `qa-regression-testing` | Retesting existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify) and impact-based regression |
| | `qa-failure-root-cause-analysis` | Classifying failures (9 categories); confirmed cause vs hypothesis |
| **Evidence & issues** | `qa-screenshot-annotation` | Capture, annotate, combine screenshots; test-case workbook rows (`write_refs`) |
| | `qa-evidence-naming` | Evidence filenames and the `SQA-Evidence/` folders (single source of truth) |
| | `qa-issue-management` | Issue list (workbook, Google Sheet or tracker): duplicate detection, new issues, status updates, the standard issue output |
| | `qa-drive-evidence` | Drive upload, verification and access; the Reference-cell link rule |

Agents in `.claude/agents/` use these skills (§15). `qa-orchestration-coordinator` selects, sequences and dispatches the agents and follows this skill; it owns the agent roster and agent routing.

## 6. Skill selection (routing)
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
| Bug retesting | issue-management (read) → regression → Issue Evidence Workflow (§7.7) |
| Complete regression | regression + functional + test-coverage-analysis |
| Release go / no-go | regression (impact-based scope) + the skills of the changed and high-risk modules + test-coverage-analysis → the §13 assessment |
| Coverage / "what's untested" | test-coverage-analysis |
| Which testing methods or techniques, in what order; a test strategy for a feature, module, build or release | testing-methodology-strategist |
| Languages, themes, viewports | rtl-language / theme / responsive |
| Screenshot evidence, naming, Drive, Excel | screenshot-annotation, evidence-naming, drive-evidence, issue-management |
| More than one agent, browser or worker, or a heavy run (full crawl, viewport/theme/language/browser matrix, performance measurement) | cpu-resource-guard, from the start |

**Evidence:** every confirmed finding goes through the *Issue Evidence Workflow* (§7.7), whichever skill found it; failure-root-cause-analysis comes first when the cause is not obvious.

## 7. Global rules (apply in every qa-* skill)
Details live in the owning skill; this section states the rule and its owner.
1. **Project context first.** Inspect the resources in §2 before testing. Never assume missing information; ask or report it.
2. **No Pass without execution.** Statuses are Pass / Fail / Blocked / Not Executed. Untested is never reported as passed, every skip has a written reason, and statuses are never copied from earlier runs.
3. **Complete coverage** (owner: qa-page-action-coverage). Visit every accessible page and execute every available action. A page loading is not a pass. Keep a record of tested and untested areas.
4. **Quality validation.**
   - Verify actual behaviour, not appearance. Validate state changes, redirects, persistence and API/UI agreement (qa-data-integrity-testing). Compute numbers independently (qa-calculation-testing).
   - Avoid false positives: a finding is a bug only after reproduction, and after qa-failure-root-cause-analysis when the cause is unclear.
   - Record limitations honestly.
5. **No duplicate issues** (owner: qa-issue-management).
   - Before reporting, compare with the existing issue list and test cases: title, description, module, functionality, steps.
   - A known issue is never re-reported: no new record and no new screenshots; report `finding → existing ID`. Only genuinely new findings get an ID.
   - Existing records are only updated as the retest workflow allows (status plus appended notes and evidence), and only when the user has authorised writing to the issue list (a request such as "retest and update the issue list" counts). Without it, report the verdicts only.
   - Records are never deleted or rewritten unless the user explicitly authorises it.
6. **Retesting** (owner: qa-regression-testing). Retest existing issues first, with their original steps. Preserve IDs and history.
7. **Issue Evidence Workflow** (owners: qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management). **Mandatory and automatic** for every newly found, confirmed, reportable issue, whichever agent or skill finds it, without waiting to be asked:

   | # | Step | Done by |
   |---|---|---|
   | 1 | **Validate:** reproduce; classify the cause (qa-failure-root-cause-analysis when unclear). A non-app failure leaves the workflow. | finder |
   | 2 | **Duplicate check** against the issue list (`find_duplicates`, read-only; open the candidates' evidence). A duplicate stops here: `finding → existing ID`, no record, no screenshots. | finder |
   | 3 | **Issue ID** from the finder's block in `artifacts/run-context.md` (alone: `next_id`). | finder |
   | 4 | **Screenshots:** the original at the relevant viewport and state, an annotated copy, and a combined image when one image cannot explain the issue (qa-screenshot-annotation). | finder |
   | 5 | **Names and folders** per qa-evidence-naming; nothing overwritten. | finder |
   | 6 | **Drive upload** of the annotated and combined images to the designated folder; verify name, folder, size and access (qa-drive-evidence). | finder |
   | 7 | **Reference column:** the issue's direct links only (rule 8) in the issue record and the test-case row. | named writer |
   | 8 | **Issue record** with the standard fields (qa-issue-management `add_issue`; test-case row `write_refs`), verified after saving. | named writer |
   | 9 | **Completeness check:** files exist and belong to the issue, annotations correct, every link opens the right file, Reference cells hold only links. | qa-evidence-validation-agent |
   | 10 | **Return** the issue with its standard issue output (qa-issue-management §3) and its evidence status. | finder (files, links) · writer (record) |

   - **Evidence status** per issue: `COMPLETED` (all steps verified) or `BLOCKED at <step>: <reason>` (e.g. `BLOCKED at upload: Drive connector not authorised`). An issue is *evidence-complete* only when `COMPLETED`.
   - A blocked step never stops the rest: keep the local evidence, use local links, continue, and report the blocker.
   - Working alone, you do every step yourself.
   - Besides screenshots, keep error logs, API/network excerpts (secrets masked) and reproduction steps wherever they apply. Never invent or alter evidence or references.
8. **Excel, issue files and Drive** (owners: qa-issue-management, qa-screenshot-annotation, qa-drive-evidence).
   - Preserve sheets, columns, formatting and data, and back up before writing. Use the existing columns; never add duplicates (the one Reference column is appended only when none exists).
   - Test-case workbooks: only the Actual Result, Execution Status, Bug ID and Reference column of executed rows are written (qa-screenshot-annotation `write_refs`); new test cases are appended rows, never edits of existing ones.
   - **Reference column rule** (owner: qa-drive-evidence). A Reference cell holds **only direct clickable file links**, one per line:
     1. the verified direct Google Drive file URL;
     2. if the upload failed, a verified local `file:///` link to the existing file in `SQA-Evidence/`;
     3. if neither is accessible, nothing.
   - Never in a Reference cell: filenames without links, plain descriptions, "Screenshot attached", "Drive upload failed", markdown link labels, unverified URLs, non-clickable paths. Every link is checked before saving (the file exists and belongs to that issue). Failures go to the notes and the report.
   - Never invent a Drive URL, and never report an upload or a link as working before it was verified.
9. **Safety.**
   - No destructive actions and no production writes without written authorisation. Use only authorised accounts and environments, and self-created test data, restored afterwards.
   - Changing a shared setting (a global rate, a feature flag, configuration other users or agents depend on) needs explicit authorisation for that setting. Record the original value, restore it afterwards, and run those tests sequentially (§8).
   - No load or stress testing. Security testing only within the authorised scope and by its owners: qa-auth-role-permission, and the non-destructive checklist of qa-security-testing-agent.
10. **Resources** (owner: qa-cpu-resource-guard). CPU 95% is a hard ceiling, not a target; aim below 80–85%.
11. **Project independence.**
    - Never hardcode a project, URL, credential, technology, module or business rule into a skill.
    - Adapt to the project's own rules, roles, supported browsers and devices; skill defaults (viewports, thresholds) apply only when the project defines none, and the report says so.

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
- **One writer per shared file, one at a time.** One named writer per run registers issues and writes the issue workbook, the test-case workbook during execution, and the bug register: bug-reporting-agent when agents are dispatched, or you when you work alone. The coordinator names the writer of each shared file, per phase, in `artifacts/run-context.md` (e.g. qa-test-analyst writes the test-case workbook while designing cases, then hands it to the named writer for execution results). Other agents put their test-case results (status, actual result, Bug ID, evidence filenames, verified Drive URLs) and findings in their own report files under `artifacts/reports/`, and the writer applies them. This prevents ID collisions and overwritten files.
- **Issue IDs in parallel runs.** Evidence is named with its issue ID before the writer registers the issue (qa-screenshot-annotation), so the coordinator reserves a block of the next free IDs for each agent that may report findings (qa-issue-management `next_id` at the start of the run) and lists the blocks in `artifacts/run-context.md`. An agent uses IDs only from its own block; a finding that duplicates a known issue takes the existing ID as the test-case row's Bug ID and gets no new evidence. Unused reserved IDs are listed in the final report and never reused by another agent.
- **Shared context:** `artifacts/run-context.md` holds the environment, build, accounts per role (names only, never passwords), the plan, the owners, the named writers, the test-data registry, the issue-ID blocks, and the **authorisations**: application writes, issue-list updates, shared settings, security-test scope, read-only database access, the Drive evidence folder, the intended evidence readers and what sharing is allowed. Anything not recorded there is not authorised. The coordinator (or you, when working alone) writes it; every agent reads it before starting and does not edit it.
- **Consolidate** all agent outputs (§11) before the final report.

## 9. Resource management
All CPU and memory rules live in **qa-cpu-resource-guard**: reading CPU and memory, thresholds, parallel limits, hold/throttle/pause, browser reuse, the conservative limit when monitoring is unavailable, and the resource log. Invoke it whenever a run uses more than one agent, browser or worker, or is heavy (full crawl, viewport/theme/language/browser matrix, performance measurement), before the first of them starts, and keep it active for the whole run. Never trade accuracy or evidence integrity for speed.

## 10. Conflict resolution
When skills overlap or disagree:
1. The user's explicit requirements for this task.
2. This skill's global rules (§7).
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
- [ ] Every confirmed issue went through the Issue Evidence Workflow (§7.7): evidence status `COMPLETED`, or `BLOCKED at <step>` with the blocker reported
- [ ] Filenames valid per qa-evidence-naming; Reference cells hold only verified direct links (Drive URL, else local file link), none fabricated
- [ ] New issues in the correct worksheet; existing records changed only as allowed
- [ ] Coverage computed with stated denominators; gaps listed
- [ ] CPU stayed within the limit (resource log)
- [ ] Blocked, untested and out-of-scope areas listed

## 13. Final report
```
## 1. Project & Environment
- Project / application type & stack / environment & build / browsers & devices / date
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

**Final assessment criteria.** Use the project's quality gates (test-architect) when they exist. Otherwise use these defaults and say they are defaults:
- **Not ready:** any open Critical bug, or a core flow (login, the main business transaction, money, permissions) failed, blocked or not tested.
- **Ready with risks:** no open Critical and every core flow passed, but open High bugs, coverage gaps or untested areas remain. Name each risk and its impact.
- **Ready:** none of the above: every in-scope area executed, no open Critical or High bug.

## 14. Skill authoring standard (for new or rewritten qa-* skills)
- A folder `.claude/skills/qa-<name>/SKILL.md`. The frontmatter `name` equals the folder name; the `description` starts with "Use when…" and lists triggers, not the workflow.
- First line after the title: the pointer back to this skill and its *Global rules*. Do not copy the global rules into the skill.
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

## 15. Working as an agent (team rules and standard output)
These rules apply to every agent in `.claude/agents/`; this skill is preloaded into each of them. The hierarchy, the ownership matrix and agent routing live in the `qa-orchestration-coordinator` agent.

**Levels:**
1. Management and orchestration: qa-manager (QA project), qa-lead (execution leadership), qa-orchestration-coordinator (dispatch and tracking), test-architect (technical approach).
2. Analysis and planning: project-context-analyzer, qa-environment-readiness-agent, qa-test-planning-agent, qa-test-analyst.
3. Core execution and specialist testing: they test, capture the evidence of what they find, and report; qa-checker independently re-verifies results.
4. Quality and reporting: they triage, validate evidence, register issues, audit coverage and consolidate.

**Before starting:**
- Read `artifacts/run-context.md`, the Project Context Report and the plan when they exist. Do not rediscover what is already known.
- Do not duplicate existing test cases, issues, datasets or automation (§2, §7.5).
- Read the full SKILL.md of each skill you use.

**Team rules** (in addition to §7):
1. **One primary owner per task** (module × test type), taken from the plan. Supporting agents only when the task needs their speciality, named in the plan.
2. **Stay in your lane.** A problem outside your ownership is an observation handed to its owner (your *Does not do* list), not tested in depth.
3. **Hand-offs, not calls.** Agents do not dispatch agents. Ask for another agent's work in the *Hand-offs* of your output; the coordinator dispatches it.
4. **Shared files have one writer** (§8):
   - `run-context.md` and the run board → the coordinator;
   - the issue workbook, the test-case workbook and the bug register → the named writer (default bug-reporting-agent).
   - Everyone else writes only their own report file and their own evidence files.
5. **Test data:** use the datasets reserved for you in the qa-test-data-agent registry. Never change another agent's data.
6. **Results path:**
   1. executing agent, with the evidence of each confirmed issue (§7.7 steps 1–6);
   2. qa-failure-triage-agent, when the cause is unclear;
   3. qa-evidence-validation-agent, pass 1 (files, relevance, annotations, names, Drive checks);
   4. bug-reporting-agent (records and Reference links, steps 7–8);
   5. qa-evidence-validation-agent, pass 2 (records and Reference cells, step 9);
   6. qa-checker;
   7. qa-coverage-audit-agent;
   8. qa-reporting-agent;
   9. qa-lead review;
   10. qa-manager assessment.

   Small runs skip the steps they do not need; the coordinator decides which.
7. **Honest reporting.** Never:
   - invent results or evidence;
   - claim an action succeeded without checking it;
   - report something untested as tested;
   - report an assumption as a confirmed bug;
   - claim 100% coverage without the denominators.
8. **Resources:** browsers, workers and parallel starts follow qa-cpu-resource-guard; the coordinator holds the run-level limit.
9. **Evidence is part of finding.** Every agent that discovers issues runs §7.7 steps 1–6 and 10 for each confirmed issue, automatically, with qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence and qa-issue-management (read-only) preloaded. A finding without its evidence and evidence status is not finished. Agents that do not execute against the application hand suspected issues to an executing agent.

**Standard agent output.** Every agent's report file and final message use these 12 parts, in this order. The default report file is `artifacts/reports/<agent>-<taskID>-<YYYYMMDD>.md` unless the agent names another. Every report file an agent writes carries its task ID, including the files of the skills it runs (`<name>-<taskID>-<YYYYMMDD>.md`), so parallel tasks never overwrite each other; a skill run outside an agent task keeps its date-only name. In a team run the resource log has one writer, the coordinator; agents that run their own browsers or workers note their throttles in their own reports.
- Write `None` or `N/A – <reason>` instead of dropping a part.
- Agents that do not execute tests put their deliverable, or its path, in part 6.
```
## 1. Agent              name · level · task ID · requested by · date
## 2. Task               the assignment as received: goal, scope, inputs
## 3. Project Context    application · environment & build · roles/accounts used (names only) · tools available
## 4. Testing Scope      in scope · out of scope (with reasons)
## 5. Actions Performed  what was actually done, in order
## 6. Execution Results  Executed / Passed / Failed / Blocked / Not Executed + the agent's own tables (or its deliverable)
## 7. Issues Found       Confirmed bugs (new, each with the standard issue output of qa-issue-management §3) · Existing issues (finding → ID) · Reopened · Observations · Questions · Non-app failures (category)
## 8. Evidence References per issue: files under SQA-Evidence/ · Reference links (Drive URL, else local file link) · evidence status · logs · network excerpts (secrets masked)
## 9. Blockers           blocker · impact · who can unblock it
## 10. Skills Used       skill → what it was used for, including the evidence and issue-reporting skills
## 11. Coverage Gaps     in-scope items not covered, and why
## 12. Completion Status Complete / Partial / Blocked · Hand-offs (→ agent: what) · next action
```
**Terms used by every agent:**

| Term | Values |
|---|---|
| Test status | Pass / Fail / Blocked / Not Executed |
| Finding class | Confirmed bug / Observation / Question / Non-app failure |
| Severity | Critical / High / Medium / Low, unless the project defines its own |
| Retest verdict | Fixed / Still Reproducible / Partially Fixed / Cannot Verify |
| Completion | Complete / Partial / Blocked |
| Evidence status | COMPLETED / BLOCKED at <step>: <reason> |
| Readiness | Ready / Ready with risks / Not ready |
