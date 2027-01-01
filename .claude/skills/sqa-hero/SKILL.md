---
name: sqa-hero
description: Use FIRST for any QA / SQA task, before any other sqa-* skill - full application, exploratory, functional, regression or retesting, UI, accessibility, visual regression, cross-browser, performance, auth/roles, data integrity, edge cases, failure root-cause analysis, coverage analysis, screenshot evidence, issue-list (Excel) updates, Google Drive uploads - and when deciding which QA skills to use, planning or parallelising a QA run, coordinating QA agents, creating or updating a QA skill, or resolving conflicting QA rules. Central controller of all sqa-* skills, for any project or technology.
---

# Skill: Hero SQA Orchestrator (Central Controller)

> **This is the top-level skill.** Every QA task starts here. Every other sqa-* skill begins by pointing back to this file, and the shared rules in `.claude/rules/` (§7) apply to all of them.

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
   - the project's testing memory (`sqa-testing-modes §6`);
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
- Prefer the project's own tools and conventions. Otherwise use what the session provides. The code snippets in these skills (e.g. Playwright) are **examples**, not requirements. In Testing Mode the UI is driven only by the session's browser or device tool, and the snippets run only through it (e.g. its page-evaluate call). The project's own framework runs only in Automation Execution Mode, and no automation code is written, saved or not (`sqa-testing-modes §2`).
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
| A genuinely separate responsibility has no skill | Create a new reusable `sqa-*` skill (§14), and add it to §5 and §6 |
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
| **00 Orchestration & run control** | `sqa-hero` | Task understanding, routing, planning, parallelism, enforcing the shared rules (`.claude/rules/`), consolidation, final report (this skill) | Once per task, first |
|  | `sqa-cpu-guard` | The one place for CPU and memory rules: concurrency of agents, browsers and workers | Run-wide limit, checked before every parallel start |
| **01–02 Strategy & test design** | `sqa-test-strategy` | The testing decision layer: which methods and techniques, why, when and in what order; risk level per feature; method → skill mapping; exclusions and capability gaps. It decides; the other skills execute | Once per task, before execution |
| **03 API & integration** | `sqa-api-test` | API contract: endpoint inventory, status codes, schema, validation and error handling | Parallel; write calls on shared data run sequentially |
|  | `sqa-contract-test` | Agreement between provider and consumers: specification, real behaviour, breaking changes between versions, webhooks | Parallel; partners only in their sandbox |
|  | `sqa-websocket-test` | Live messages: connection, order, duplicates, reconnect, receivers | Parallel, with two clients |
| **04 Functional & exploratory** | `sqa-functional-test` | Feature behaviour: CRUD flows, validation, search/filter/sort/pagination, per-field EP/BVA, messages | Parallel per module, on reserved data |
|  | `sqa-exploratory-test` | Charter-based exploration: journeys, tours, unexpected behaviour, missing features | Parallel per charter |
|  | `sqa-page-coverage` | Systematic inventory and execution of every page and action per role; page and action ledgers | Parallel per role and module |
|  | `sqa-edge-case-test` | Scenario-level edge cases from business rules: interruptions, repetition, invalid transitions, time | Parallel, on reserved data |
|  | `sqa-calculation-test` | Independent expected values: totals, tax, discount, commission, rounding, dates, currency | Parallel, on reserved data |
|  | `sqa-notification-test` | Emails, SMS, push and in-app messages: receivers, content, links, time, preferences, duplicates | Parallel, test receivers only |
|  | `sqa-file-test` | Imports, exports and generated documents: content, encoding, error lines, repeats | Parallel, on reserved data |
|  | `sqa-audit-trail-test` | Who did what and when: complete, right, unchangeable, visible to the right roles | After the actions it checks |
| **05 Test data & database** | `sqa-data-integrity-test` | Data correct everywhere: cross-panel/role sync, UI ↔ API ↔ export, relations, duplicates, concurrency | Sequenced around the write it checks |
|  | `sqa-data-migration-test` | Before and after a migration or import: counts, sums, values, relations, repeat, way back | Around the migration its owner runs |
|  | `sqa-test-data-registry` | The registry of every entity testing creates (`.env.test-data.local`), its statuses, protection after a failure, the link to the defect, approved deletions only, destructive cleanup in automation | Around every test that uses data; parallel writers are safe |
| **06 Accessibility & security** | `sqa-accessibility-test` | WCAG: keyboard, focus, names and labels, contrast, ARIA, reflow | Parallel |
|  | `sqa-permission-test` | Login, sessions, roles, permissions, direct URL/API access, IDOR, escalation | Parallel on its own accounts; never alongside permission changes |
|  | `sqa-threat-model` | Threat model, security test plan, the authorised scope and its gate `security_scope.py` | First in every security assessment |
|  | `sqa-login-security-test` | Sign-in in depth: password policy, reset, lockout, MFA bypass, enumeration, single sign-on handling | Parallel, on its own accounts |
|  | `sqa-session-security-test` | Sessions and tokens in depth: JWT validation, expiry, refresh, logout, fixation, concurrent sessions | Parallel, on its own accounts |
|  | `sqa-tenant-isolation-test` | Data of different customers stays apart on every path | Parallel, with two test tenants |
|  | `sqa-web-security-test` | The OWASP Top 10:2025 map; request forgery, redirects, framing, errors, security logging | Parallel, on its own records |
|  | `sqa-api-security-test` | The OWASP API Security Top 10 2023 map; protected fields, excess data, methods, limits, inventory | Parallel, on its own records |
|  | `sqa-injection-test` | XSS, SQL and NoSQL injection, server-side requests, path traversal, formulas, with harmless probes | Parallel; its records appear in lists |
|  | `sqa-upload-security-test` | Dangerous files: type, name, active content, address, access | Parallel, on its own records |
|  | `sqa-data-exposure-test` | Where sensitive data appears without need | Parallel, mostly read-only |
|  | `sqa-business-security-test` | Abuse of valid functions: steps, prices, coupons, payments, duplicates, limits, approvals | Sequential on shared stock or coupons |
|  | `sqa-security-config-test` | Headers, CORS, cookie flags, TLS, debug output, configuration, by reading | Parallel, read-only |
|  | `sqa-dependency-check` | Third-party packages: advisories, age, lock files, integrity | Parallel, read-only |
|  | `sqa-secret-scan` | Secrets in files, history and bundles; values are never printed | Parallel, read-only |
|  | `sqa-mobile-security-test` | The app on the device, by OWASP MASVS group | One device per run |
|  | `sqa-risk-score` | Finding class, CVSS 3.1 with reasoning, severity | After each security finding |
| **07 Cross-browser, responsive & localization** | `sqa-browser-test` | Supported-browser compatibility matrix | Parallel within the CPU limit |
|  | `sqa-responsive-test` | Viewport matrix: layout, navigation, tables, modals, touch | Parallel |
|  | `sqa-theme-test` | Dark and light themes, per-theme contrast, persistence | Parallel, on its own accounts |
|  | `sqa-language-test` | Languages, RTL/LTR, translations, switching | Parallel, on its own accounts |
| **08 Visual & UI** | `sqa-visual-test` | Baseline vs current comparison; baseline management | Needs stable pages; not alongside changes to them |
|  | `sqa-ui-test` | Visual consistency, overlap, assets, component states (loading/empty/error) on single screens | Parallel |
| **09 Performance & reliability** | `sqa-performance-test` | Page and API timings, Web Vitals, request hygiene, assets, the app's resource growth | Alone on the machine |
|  | `sqa-reliability-test` | Repeated runs, failing dependencies, retries, timeouts, restarts; no load | Alone in its environment while failures are simulated |
|  | `sqa-backup-recovery-test` | A real restore into a separate environment, recovery time and data loss, drills | Alone; never over an environment in use |
| **10 Evidence & documentation** | `sqa-screenshot` | Capture, annotate, combine and verify screenshots with nothing blurred, masked or covered (sqa-evidence-integrity §5); test-case workbook rows (`write_refs`) | Parallel, per issue |
|  | `sqa-evidence-naming` | Evidence filenames and the `SQA-Evidence/` folders (single source of truth) | Parallel |
|  | `sqa-drive-upload` | Drive upload, verification and access; the Reference-cell link rule | Parallel, per issue |
| **11 Defect management & RCA** | `sqa-issue-tracking` | Issue list (workbook, Google Sheet or tracker): duplicate detection, new issues, status updates, the standard issue output | Reads in parallel; one writer at a time |
|  | `sqa-root-cause` | Classifying failures (the root-cause categories, or Unknown – insufficient evidence); confirmed cause vs hypothesis | Parallel, per failure |
| **12 Regression & retesting** | `sqa-regression-test` | Retesting existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify) and impact-based regression | Retests before regression; regression parallel per module |
| **13 Reporting & quality gates** | `sqa-test-coverage` | Coverage measurement across requirements, modules, roles, browsers and viewports; gaps | After execution |

Agents in `.claude/agents/` (one folder per STLC phase, `sqa-agent-coordination §3`) use these skills. `sqa-coordinator` selects, sequences and dispatches the agents and follows this skill; it owns the agent roster and agent routing.

## 6. Skill selection (routing)
**Mode first** (`sqa-testing-modes §1`): every task runs in Testing Mode unless the user explicitly asked for automation code, its review or its execution. No skill writes automation code in Testing Mode, and none turns test cases into scripts on its own.

**Start every new testing task with `sqa-test-strategy`**, before any execution skill runs. It writes the Testing Strategy Report: the methods with the facts behind them, the execution sequence with the executing skill of each step, the exclusions with their reasons, and the capability gaps. Use the full report for a feature, module, build, release or new project, and the short form for a narrow task. Reuse a current report for the same build and scope.
- The sequence follows each feature's risk and dependencies, so a payment flow and a profile page get different methods and orders. It is never a fixed list.
- Its Execution Sequence is the input of the §8 plan. This skill keeps the safety rules (sequential vs parallel, one writer, CPU limits) and coordinates the execution.
- The table below is the quick index you and the strategist use to cross-check the skills.

Select by what the task needs, not by skill names. Do not run a skill just because it exists. When a request matches several rows, use the union of their skills, ordered by the dependencies in §8. The table names skills without `sqa-` and without a final `-test` (`api` = sqa-api-test); it is an index: read the full SKILL.md of every selected skill before running it.

| Task | Skills |
|---|---|
| Full application testing | page-coverage → exploratory → functional (+ data-integrity, calculation, permission, api, ui, accessibility, responsive, theme, language, as in scope) → edge-case on high-risk flows → test-coverage |
| UI testing | functional + ui + accessibility (+ visual when a baseline exists or is requested) |
| Multi-role / multi-panel sync (e.g. admin → vendor) | data-integrity + permission + functional |
| Money, totals, invoices | calculation + data-integrity |
| API testing | api (+ permission for access, performance for timings) |
| Login, roles, permissions | permission |
| **Any security test** | always threat-model first (scope gate, `sqa-security-scope §1`), then only what the plan names |
| Security assessment of a web application or API | threat-model → dependency-check + secret-scan + security-config → permission + login-security + session-security → web-security / api-security with injection, upload-security, data-exposure → business-security → risk-score |
| Several customers in one system | tenant-isolation + permission |
| Mobile app security | mobile-security + api-security |
| Is a secret or a vulnerable package in the project? | secret-scan / dependency-check |
| Security regression after a fix | regression (security set) + the skill that found the weakness |
| Emails and notifications / imports, exports, documents / history of changes | notification / file / audit-trail |
| Live updates / API versions and partners | websocket / contract |
| Data migration | data-migration + data-integrity + calculation |
| Unstable flows, failing integrations / backup and restore | reliability / backup-recovery |
| Search and filters / dates and time zones | functional + data-integrity / calculation + edge-case + language |
| Performance investigation | performance + root-cause |
| Cross-browser validation | browser + visual |
| Visual check after a release or redesign | visual (+ responsive / theme / language matrices) |
| Accessibility audit | accessibility (+ theme for other themes) |
| "What did we miss?" / risky flow deep dive | edge-case (+ exploratory) |
| Bug investigation / failing test | root-cause → issue-tracking |
| Bug retesting | issue-tracking (read) → regression → Issue Evidence Workflow (sqa-evidence-integrity §1) |
| Complete regression | regression + functional + test-coverage |
| Release go / no-go | regression (impact-based scope) + the skills of the changed and high-risk modules + test-coverage → the §13 assessment |
| Coverage / "what's untested" | test-coverage |
| Which testing methods or techniques, in what order; a test strategy for a feature, module, build or release | test-strategy |
| Languages, themes, viewports | language / theme / responsive |
| **Any screenshot captured, annotated, combined or compared as evidence**, in any task (bug, retest, before/after, exploratory, visual, Excel test cases) | always screenshot + evidence-naming (+ drive-upload for uploads and links, + issue-tracking for issue records) |
| **Any test data created, used, changed, or asked to be deleted**, and any automation with a teardown | always test-data-registry (`sqa-test-data-preservation`) |
| More than one agent, browser or worker, or a heavy run (full crawl, viewport/theme/language/browser matrix, performance measurement) | cpu-guard, from the start |

**Evidence:** every confirmed finding goes through the *Issue Evidence Workflow* (sqa-evidence-integrity §1), whichever skill found it; sqa-root-cause comes first when the cause is not obvious.

**Screenshots:** no other skill, agent or ad-hoc tool captures or annotates evidence in its own way. Whichever skill needs a screenshot, `sqa-screenshot` is selected with it, and the preservation policy applies (sqa-evidence-integrity §5, zero tolerance): nothing is blurred, masked, hidden, redacted, pixelated or covered, and a defective image is rejected and regenerated.

## 7. Global rules (in `.claude/rules/`)
The shared rules live in `.claude/rules/`, and Claude Code loads them automatically into every session and agent in the project. If they are not in your context (for example, because the skills were installed without that folder), read them before testing. Other files cite them by file and section, e.g. `sqa-evidence-integrity §1`.

| File | Holds |
|---|---|
| `sqa-core-rules.md` | Project context first; no Pass without execution; complete coverage; quality validation; no duplicate issues; retesting; safety; resources; project and platform independence; conduct of every agent and skill |
| `sqa-evidence-integrity.md` | The Issue Evidence Workflow (10 steps, owners, evidence status); Excel, issue files and Drive, including the Reference column rule; minimum bug content; evidence beyond screenshots; the screenshot preservation policy and its quality check (§5) |
| `sqa-quality-gates.md` | When a bug is confirmed, a result passed, a task complete and a release ready; who enforces each gate |
| `sqa-agent-coordination.md` | Activation and dispatch; the communication workflow; phases; team rules; results path; standard agent output; terms |
| `sqa-testing-modes.md` | The four modes (testing by default; automation code generation, review and execution only on the user's explicit request) and the test execution memory |
| `sqa-test-data-preservation.md` | No automatic deletion of test data; harmless vs destructive cleanup; the registry and its statuses; what happens when a test fails; credentials; the approval a deletion needs |
| `sqa-security-scope.md` | The authorised scope and its gate; what a security check may and may never do; finding classes, proof and scoring; secrets and evidence; who does what |

## 8. Execution planning and parallel execution
Before testing, turn the strategist's Execution Sequence (§6) into the plan, shared with every agent (see below). Its dependencies and parallel groups are kept unless a rule in this section forbids them:
```
| Step | Skill | Scope (modules / pages / roles) | Depends on | Parallel group | Owner (agent or self) | Evidence expected | Risk |
```
- **Order by risk:** business-critical and high-risk modules first (money, permissions, data loss, core journeys, recent changes).
- **Dependencies:** discovery (sqa-page-coverage) comes before skills that need its inventory; role accounts are verified before role-based skills; baselines exist before visual comparison.
- **Sequential:**
  - flows that change shared data (cross-role sync, calculations on shared records, permission changes);
  - performance measurements, which run alone on a quiet machine;
  - anything that writes to the same file;
  - tests that change per-account preferences (language, theme, saved filters) on an account other agents also use.
- **Parallel:** independent modules, and read-only checks on different pages (accessibility, UI, visual capture of stable pages, coverage analysis), within the sqa-cpu-guard limits.

**Parallel execution rules:**
- **One owner per module × test type.** No two agents test the same thing.
- **One writer per shared file, one at a time.** One named writer per run registers issues and writes the issue workbook, the test-case workbook during execution, and the bug register: sqa-bug-reporter when agents are dispatched, or you when you work alone. The coordinator names the writer of each shared file, per phase, in `artifacts/run-context.md` (e.g. sqa-test-analyst writes the test-case workbook while designing cases, then hands it to the named writer for execution results). The test-data registry is the one exception: every agent writes its own entities, through a tool that locks the file (`sqa-test-data-preservation §3`). Other agents put their test-case results (status, actual result, Bug ID, evidence filenames, verified Drive URLs) and findings in their own report files under `artifacts/reports/`, and the writer applies them. This prevents ID collisions and overwritten files.
- **Issue IDs in parallel runs.** Evidence is named with its issue ID before the writer registers the issue (sqa-screenshot), so the coordinator reserves a block of the next free IDs for each agent that may report findings (sqa-issue-tracking `next_id` at the start of the run) and lists the blocks in `artifacts/run-context.md`. An agent uses IDs only from its own block; a finding that duplicates a known issue takes the existing ID as the test-case row's Bug ID and gets no new evidence. Unused reserved IDs are listed in the final report and never reused by another agent.
- **Shared context:** `artifacts/run-context.md` holds the environment, build, accounts per role (names only, never passwords), the plan, the owners, the named writers, the test-data registry, the issue-ID blocks, and the **authorisations**: application writes, issue-list updates, shared settings, deletions (`sqa-test-data-preservation §7`), security-test scope (with `artifacts/security-scope.json`, `sqa-security-scope §1`), simulated failures and restore targets, online package lookups, read-only database access, the Drive evidence folder, the intended evidence readers and what sharing is allowed. Anything not recorded there is not authorised. The coordinator (or you, when working alone) writes it; every agent reads it before starting and does not edit it.
- **Consolidate** all agent outputs (§11) before the final report.

## 9. Resource management
All CPU and memory rules live in **sqa-cpu-guard**: reading CPU and memory, thresholds, parallel limits, hold/throttle/pause, browser reuse, the conservative limit when monitoring is unavailable, and the resource log. Invoke it whenever a run uses more than one agent, browser or worker, or is heavy (full crawl, viewport/theme/language/browser matrix, performance measurement), before the first of them starts, and keep it active for the whole run. Never trade accuracy or evidence integrity for speed.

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
5. Move **environment, automation, test-data and third-party failures** (sqa-root-cause) out of the bug list into their own section.
6. Consolidate evidence: every bug's evidence status is `COMPLETED`, or `BLOCKED at <step>` with the blocker reported; every Reference cell holds only verified links (Drive, else local).
7. Update coverage with sqa-test-coverage.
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
- [ ] Every confirmed issue went through the Issue Evidence Workflow (sqa-evidence-integrity §1): evidence status `COMPLETED`, or `BLOCKED at <step>` with the blocker reported
- [ ] Every screenshot passed the quality check of sqa-evidence-integrity §5: nothing blurred, masked, hidden, covered, cropped or resized
- [ ] Filenames valid per sqa-evidence-naming; Reference cells hold only verified direct links (Drive URL, else local file link), none fabricated
- [ ] New issues in the correct worksheet; existing records changed only as allowed
- [ ] Coverage computed with stated denominators; gaps listed
- [ ] Every entity created is registered; the data of every failure is preserved and linked; nothing deleted without the user's approval; `verify` and `leaks` exit with 0 (sqa-test-data-registry)
- [ ] Security: every check had the gate's permission; every finding has one class; Critical and High validated by sqa-checker or marked pending; what was not authorised is listed
- [ ] CPU stayed within the limit (resource log)
- [ ] Blocked, untested and out-of-scope areas listed
- [ ] Mode respected: no automation code in Testing Mode (`sqa-testing-modes §2`)
- [ ] Run saved to the testing memory, or the report says why not (`sqa-testing-modes §6`)

## 13. Final report
18 parts, in this order. A part without content says `None` or `N/A – <reason>`; no part is dropped.
```
## 1. Executive Summary
- What was tested, the result in three sentences, the most important risks, the readiness in one line
## 2. Testing Scope
- In scope / out of scope / modules with pages visited and actions executed / capability gaps
## 3. Environment Details
- Project, application type, business domain, stack / environment & build / browsers & devices / roles (names only) / dates / mode / testing memory (path, or NOT SAVED – reason)
## 4. Testing Methodology
- Methods selected and excluded, with reasons (Testing Strategy Report) / techniques used / | Skill | Scope | Status (completed / partial / blocked) |
## 5. Test Execution Summary
- Planned: / Executed: / Passed: / Failed: / Blocked: / Not Executed:, overall and per module
- Retests: Fixed: [IDs] / Still Reproducible: [IDs] / Partially Fixed: [IDs] / Cannot Verify: [IDs + reason]
## 6. Passed Tests
| TC or check | Module | Observed result |
## 7. Failed Tests
| TC or check | Module | Expected | Actual | Issue ID |
## 8. Blocked Tests
| TC or check | Blocker | Who can clear it |
## 9. Not Executed Tests
| TC or check | Reason | Risk that remains |
## 10. Confirmed Bugs
- New issues with the standard issue output (sqa-issue-tracking §3) / existing issues skipped: | Finding | Existing ID |
- Observations / questions / environment, automation, test-data, third-party failures (category, next action)
## 11. Security Findings
- Authorised scope (hosts, categories, until) / not authorised
| ID | Title | Class | OWASP category | CVSS vector and score | Severity | Validation |
- Coverage map of the OWASP categories. Without security testing: "Not tested – <reason>", never "no findings"
## 12. Severity and Risk Assessment
| Severity | Confirmed bugs | Confirmed Vulnerabilities | / open risks with likelihood × impact
## 13. Evidence References
- SQA-Evidence/ / per issue: files, Reference links, evidence status [ID – filename – Drive URL or local link – COMPLETED / BLOCKED at <step>] / workbook changes
- Test data: created / reused / preserved [registry name – status – defect] / deletions requested, approved, done
## 14. Reproduction Instructions
- Per confirmed issue: preconditions, steps, test data by registry name, reproducibility (or the link to the record)
## 15. Regression Impact
- Areas that a fix can affect / regression executed / regression recommended
## 16. Coverage Analysis
- From sqa-test-coverage, with numerators and denominators / gaps
## 17. Recommendations
- Ordered by risk: what to fix first, what to test next, limitations of this run (tools, access, uploads, CPU)
## 18. Release Readiness Assessment
- Ready / Ready with risks / Not ready, with the reasons (`sqa-quality-gates §5`)
```
Every number is counted from the ledgers, the workbook and the files on disk, not from memory.

- Long lists (parts 6 to 9) may be a table in an attached file, with its path and the exact count in the report.
- Coverage is never estimated. Without a denominator the report says "not measured".

**Final assessment:** the release-readiness gates of `sqa-quality-gates §5`.

## 14. Skill authoring standard (for new or rewritten sqa-* skills)
- A folder `.claude/skills/sqa-<testing-method>/SKILL.md`, in lower-case kebab-case, short and in plain words. Testing skills end in `-test`; details belong in the description, not in the name. The frontmatter `name` equals the folder name; the `description` starts with "Use when…" and lists triggers, not the workflow.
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
- Newer skills also carry, inside these sections: **Preconditions** (§3); a scenario table with Positive, Negative and Boundary / edge rows and their expected results (§4); **Failure classification** (§5); **Evidence** and **Reporting** (§7).
- One responsibility per skill. Name the owner of every neighbouring responsibility instead of repeating it.
- Project-independent:
  - no project names, URLs, credentials, modules or business rules;
  - tools are discovered, not assumed;
  - defaults are labelled as defaults.
- Existing skills are not rewritten only to match this standard. Valid layouts: this 10-section layout; the earlier 9-section layout with inline common rules; and the compact reference layout (rules, code, steps, output) of the tooling skills sqa-evidence-naming, sqa-issue-tracking and sqa-drive-upload. In every layout the description starts with "Use when…" (or "Use FIRST / Use whenever…").

## 15. Working as an agent
The team rules live in `.claude/rules/sqa-agent-coordination.md`: activation and dispatch, the communication workflow, levels, team rules, results path, the 12-part standard output, and terms. The hierarchy, the ownership matrix and agent routing live in the `sqa-coordinator` agent. This skill is preloaded into every agent for routing (§5, §6), planning and parallel execution (§8), conflict resolution (§10) and consolidation (§11).
