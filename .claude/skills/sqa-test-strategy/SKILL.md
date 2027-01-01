---
name: sqa-test-strategy
description: Use when a new testing task starts (right after sqa-hero, before any execution skill runs) and whenever someone asks which testing method or test design technique to use, why, when or in what order - smoke vs sanity, retesting vs regression, black/grey/white box, equivalence partitioning, boundary values, decision tables, state transitions, pairwise, use case and end-to-end, integration, data integrity, non-functional methods - or needs a risk-based, dependency-aware test strategy for a feature, module, build, release or new project, a decision on what can run in parallel, what to exclude and why, or a check that the planned coverage is enough.
---

# Skill: Testing Methodology Strategist (testing decision layer)

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Purpose and scope
The decision layer above the execution skills. For a feature, module, build, release or application it decides **which testing methods** are needed, **why**, **when**, **in what order**, and **which existing skill executes each one**, and which methods are left out and why. It executes nothing itself: the existing skills do the testing.
- **In scope:** feature analysis for testing; the risk level per feature; method and technique selection (§4.3); the dependency-aware sequence and parallel groups; method → skill mapping; excluded methods; capability gaps; the planned-coverage checklist.
- **Not in scope (owner):**
  - executing any test, and designing its test cases → the executing skill of each method (§4.3); in a team run, sqa-test-analyst designs the test cases;
  - task understanding, coordination, the plan table, the parallel-safety rules and consolidation → sqa-hero (§2, §8, §11). This skill's sequence is the input of the hero's §8 plan;
  - CPU limits of the parallel groups → sqa-cpu-guard;
  - the smoke set and the impact-based selection of regression test cases → sqa-regression-test;
  - measuring the coverage actually achieved → sqa-test-coverage;
  - the agent roster and dispatch → sqa-coordinator. In a team run, sqa-architect applies this skill per module, and sqa-test-planner turns the result into the Test Execution Plan.

## 2. When to activate
- **At the start of every new testing task**, before any execution skill runs (hero §6). A full report for a feature, module, build, release or new project; the short form (§7) for a narrow task, such as one retest, one screen or one endpoint.
- "Which testing method should I use?", "how should we test X?", "what first?", "smoke or sanity?", "do we need regression?", "test strategy for…", "is this enough coverage?".
- When the facts change mid-run (a new build, a fix arrives, the scope changes, a blocker cuts off a flow): re-decide only the affected rows.
- A task that already has a current Testing Strategy Report for the same build and scope reuses it.

## 3. Required inputs
Reuse what hero §2, the Project Context Report or an earlier strategy report already established; do not rediscover it.
- **Objective and scope:** feature, module or release; roles; environments; deadline.
- **Application facts:** type (web, mobile, API, desktop); the layers the feature touches (UI, API, storage, third parties); roles and tenancy. Technology is named only from evidence (project files, docs, observed network traffic), never assumed.
- **Requirements and business rules:** acceptance criteria, rules with their numbers, status lists. A missing rule becomes a **Question**: the method that needs it stays selected, and its expected results are Blocked until the rule is answered.
- **Change information:** what changed in this build (release notes, diff, fixed-bug list).
- **History:** existing test cases, the issue list (open issues, fixes awaiting retest), defect history, earlier strategy reports and execution history (`artifacts/`, regression history), so completed work is not repeated; the project's testing memory (`sqa-testing-modes §6`).
- **Capabilities and authorisations:** tools available (hero §3), accounts per role, and the authorisations in `artifacts/run-context.md` (application writes, security scope, shared settings, read-only database access).
- **The installed skills:** `ls .claude/skills ~/.claude/skills 2>/dev/null`, and the description of each skill you map a method to.

## 4. Workflow
1. **Facts.** Write down:
   - the feature in one line, the application type and the business domain (§4.5);
   - the layers and roles it touches, its business rules, and what changed.

   Label every inferred fact as *inferred*.
2. **Critical workflows and failure points.** List the end-to-end journeys the feature belongs to. For each, note where it can fail: input, rule or calculation, state change, permission, data crossing roles or systems, external integration, presentation.
3. **Risk level** (§4.1).
4. **Select methods.** Start from the decision rules (§4.2), then check every catalogue row (§4.3) against the facts:
   - a method is selected only when a fact from steps 1–2 requires it, and its reason cites that fact;
   - the minimum depth of the risk level (§4.1) is always met.
5. **Map to skills.** Map each selected method to the skill that executes it (§4.3), and confirm from that skill's description, or its full SKILL.md when the scope is unclear, that it covers the activity. A method that no installed skill covers is a **capability gap**: report it with a recommendation to create or update a skill (hero §4). It is never shown as executed.
6. **Sequence** (§4.4): order by hard dependencies first, then by risk; mark the parallel groups and give the reason for each sequential step. Payment and profile features do not share a sequence.
7. **Exclusions.** Every catalogue method a reader could expect but that is not selected gets one row, with one of these reasons:
   - not applicable (name the fact);
   - outside the agreed scope;
   - already covered (by which report, on which build);
   - not authorised;
   - no capability;
   - cut by the time box (§4.4), which makes it a named risk in the final assessment.
8. **Coverage checklist:** the planned coverage, adapted to the feature (§7).
9. **Hand over** the report before execution: to the hero's §8 plan, or in a team run to sqa-coordinator and sqa-test-planner. When a fact changes, redo steps 3–8 for the affected rows only.

### 4.1 Risk level
Score **impact** and **likelihood** from 1 to 3 each. The risk score is L × I (1–9), the same module score sqa-architect records.
- **Impact:** business criticality, user impact, data sensitivity, financial or legal exposure.
- **Likelihood:** transaction complexity, integration complexity, the size of this change and how often the area changes, historical defects, how new the code is.

| Level | When | Minimum depth (never cut by the time box) |
|---|---|---|
| **Critical** | Score 9, or the feature moves money, grants access (authentication, permissions), computes financial figures, places or changes orders, bookings or payments, or can lose or expose data, whatever its score | Positive and negative tests, with EP and BVA on every input. A decision table wherever rules combine, and state transitions wherever statuses exist. End-to-end tests for each critical workflow. Integration and data integrity across roles and systems. Role-permission tests and edge cases. Regression around every change. One exploratory session on the flow. |
| **High** | Score 6, or stock and inventory, bookings, important admin settings, or external integrations | Positive and negative tests, with BVA on ranged inputs. The rule or state technique that fits. Integration and data integrity where data crosses roles. Regression around changes. |
| **Medium** | Score 3–4: search, filters, reports, standard forms | Positive tests and the key negative ones, with EP on inputs. Checklist UI checks. Regression of the module when it changed. |
| **Low** | Score 1–2: static content, informational pages, minor visuals | It loads with the right content, and its links and actions work. Checklist UI checks. Regression only when it changed. |

- The category in the *When* column sets a floor: a lower score never lowers the level, and a higher score raises it.
- **Low risk means less depth, never untested:** core functionality is still executed.
- Matrices (viewports, themes, languages, browsers) are not part of the minimum depth. The target is the full matrix on Critical and High pages and a sample (pairwise, or the smallest and largest viewport) on Medium and Low pages. The time box (§4.4) may reduce a Critical or High matrix to a sample; the reduction is a named risk. Always say which matrix was used.

### 4.2 Decision rules (starting points, not fixed rules)
| Fact | Methods |
|---|---|
| New build received | Smoke |
| Small bug fix received | Retesting of the fix + sanity of the changed area |
| A fix or change touches a shared component or service (layout, shared form, common API) | Regression everywhere it is used (impact-based), not only sanity |
| New feature | Functional positive + negative, then the techniques its inputs and rules need |
| Numeric, length, date or quantity range | Boundary value analysis |
| Inputs fall into classes | Equivalence partitioning |
| Several conditions decide one outcome | Decision table |
| Statuses or workflow steps | State transition (valid and invalid moves) |
| A user goal over several steps | Use case + end-to-end |
| Data written in one panel, role or system and read in another | Integration + data integrity |
| The UI depends on an API | API functional + contract/schema + error handling |
| More than one role | Authentication + authorization |
| Several customers, companies or branches in one system | Tenant isolation |
| Sign-in, money, personal data, uploads, public endpoints, or an integration was added or changed | Threat model, then the security methods it selects, within the authorised scope |
| Prices, discounts, payments, limits or approvals | Business-logic security, next to calculation and decision table |
| Third-party packages were added or upgraded; the project files are available | Dependency and secrets review |
| The feature sends messages, creates files or runs jobs | Notification, file processing |
| Somebody must be able to prove later who did what | Audit trail |
| Live updates | WebSocket and real-time |
| Several clients or partners use one API | Contract |
| The flow depends on a service that can fail | Reliability |
| Data that cannot be recreated | Backup and restore |
| A change may affect existing features | Regression (impact-based) |
| Undocumented or unknown behaviour | Exploratory (session-based) |
| Many parameters with many values | Pairwise |
| Money or calculations | Calculation (independent expected values) + BVA + decision table for the rules |
| More than one supported browser / screen size | Cross-browser / responsive |
| More than one language or an RTL language | Localization + RTL |
| Dark and light themes | Theme (+ visual checks) |
| An approved baseline exists | Visual regression |
| Slowness, heavy pages, or a release with heavy changes | Performance |
| The deadline cannot fit the selected methods | Time-box cuts (§4.4) |
| Data migration or schema change | Data migration + data integrity |
| A critical business operation | Risk-based depth (§4.1) + end-to-end |

### 4.3 Method catalogue → executing skill
Skills are named without `sqa-` and without a final `-test`: *functional* is sqa-functional-test, *root-cause* is sqa-root-cause. The full names are in hero §5. **Gap** means no installed skill executes the method.

When a row names two or more skills, each takes its own part, and no check runs twice:
- per-field validation → functional;
- amounts, thresholds, rounding and money rules → calculation;
- flow-level limits and invalid moves → edge-case;
- what each role, panel or system shows → data-integrity.

| Group | Method | Select when | Executed by | Note |
|---|---|---|---|---|
| **A. Approach** | Black box | Every feature: behaviour judged from requirements, UI and API | All executing skills | The default |
| | Grey box | API, network or read-only storage access exists and the risk is in data or integration | api, data-integrity (read-only storage: sqa-database-tester in a team) | Access recorded in run-context |
| | White box | Code paths and branches must be covered | **Gap**: developers' unit tests | Recommend only; QA reads code only to design cases |
| | Positive / negative | Every feature: valid paths and rejected inputs or actions | functional (fields, flows), api (requests), permission (forbidden actions) | Negative is never optional for inputs, money or permissions |
| | Static | Requirements, designs and existing test cases before execution: missing, ambiguous or conflicting rules | This skill (the Questions list); traceability → test-coverage | No execution |
| | Dynamic | Anything that runs the application | All executing skills | — |
| | Manual vs automated | Testing Mode (the default, `sqa-testing-modes §1`): every check runs manually or exploratory, and stable, repeated, high-value checks (smoke, critical regression, large matrices) are listed as automation *recommendations*. Automation runs only in an automation mode the user asked for. | In an automation mode: sqa-automation-engineer with the project's framework | Never selected in Testing Mode. A new framework needs approval (sqa-architect) |
| **B. Design** | Equivalence partitioning | Inputs with classes of valid and invalid values | functional (per field), edge-case (flow level) | — |
| | Boundary value analysis | Ranges: amounts, lengths, quantities, dates | functional (per field), edge-case (flow limits such as stock 0/1), calculation (thresholds, rounding) | — |
| | Decision table | An outcome depends on combined conditions (eligibility, pricing, approval thresholds) | calculation (money rules), functional (other rules) | A missing combination is a Question |
| | State transition | An entity has statuses | functional (valid moves), edge-case (invalid moves, replayed requests), data-integrity (the status each role sees) | — |
| | Use case | A user goal over several steps | functional; exploratory (journeys) | — |
| | Pairwise | Three or more parameters with several values each (browser × viewport × theme × language, filter combinations) | The matrix owners (browser, responsive, theme, language); functional or edge-case for input combinations | Say pairwise was used; Critical pages get the full matrix |
| | Error guessing | Known weak spots: double submit, refresh mid-flow, empty data, earlier bugs | edge-case, exploratory | — |
| | Exploratory / session-based | Unknown behaviour, a new feature, thin documentation; Critical flows after scripted tests | exploratory (charters, time boxes) | — |
| | Checklist-based | Broad, repeatable quality checks | ui, accessibility, page-coverage (ledgers) | — |
| **C. Functional level** | Smoke | New build or environment: is it testable? Broad and shallow | The smoke set of regression, executed with functional | Always first; if it fails, the build is not testable (§4.4) |
| | Sanity | After a small fix or change: does the changed area work well enough for deeper testing? Narrow and shallow | regression (retest scope and neighbouring flows) | The changed component, under the nearest variants of the failing condition: the neighbouring viewport, the default language or theme, the other states of the same screen |
| | Functional | Every feature | functional | — |
| | Integration | Data or calls cross components, panels or services | api (UI ↔ API), data-integrity (panel, role or system sync) | — |
| | System | The whole application against its requirements | The hero's full-application route (hero §6) | — |
| | End-to-end | Complete business journeys across roles and systems | functional + data-integrity (+ calculation for money) | — |
| | Regression | A change may break features that worked before | regression (impact-based selection) | — |
| | Retesting | A reported bug's fix is deployed in the environment under test | regression (retest workflow); sqa-retester in a team | — |
| | Acceptance / UAT | The business must accept the feature | Acceptance criteria → functional. UAT → business users; QA prepares the checklist. | UAT is never reported as executed by QA |
| **D. API & backend** | API functional, contract, schema | An API exists (documented or observed) | api | — |
| | Consumer contract, versions, webhooks | Several clients or partners use the API | contract | Partners only in their sandbox |
| | Real-time | Live updates | websocket | Many connections are load: a **gap** |
| | Notifications, file processing | Messages, imports, exports, documents, jobs | notification, file | Test receivers only |
| | Audit trail | A history of actions is required | audit-trail | — |
| | Authentication / authorization | Login, sessions, roles, restricted data or actions | permission | — |
| | Database | Read-only storage access is authorised | data-integrity (sqa-database-tester in a team) | Read-only, never writes |
| | Data integrity | Data shown in several places, exported or related | data-integrity | — |
| | Transaction | Multi-step writes that must succeed or fail together (order + stock + payment), or concurrent writes | data-integrity (partial failure, concurrency), edge-case (interruptions), calculation (amounts) | — |
| | Error handling | Invalid input, failing dependencies, network loss | api (codes, error bodies), ui (error states), edge-case (interruptions) | — |
| **E. Non-functional** | Performance | Slow pages or actions, heavy pages, a release with heavy changes | performance | Single-user or light authorised concurrency |
| | Load, stress, spike, endurance, scalability | The user asks about capacity under traffic | **Gap** (sqa-core-rules §7: no load or stress testing) | Excluded unless a dedicated, controlled load test is authorised with its own plan and tool |
| | Security: access | Login, roles, tenants, within the authorised scope | permission, tenant-isolation; in depth: login-security, session-security | Scope gate first (`sqa-security-scope §1`) |
| | Security: application | A web page, an API or an app takes input from outside | threat-model first; then web-security, api-security, sqa-injection-test, upload-security, data-exposure, mobile-security | Only what the threat model selects |
| | Security: business logic | Money, stock, rewards, limits, approvals | business-security | Sandbox payments |
| | Security: static and passive | Project files or responses can be read | dependency-check, secret-scan, security-config | The safest start |
| | Penetration testing, compliance audit | The user asks for a formal test or certificate | **Gap**: a qualified specialist | Findings are mapped to OWASP categories only |
| | Usability | Task flows, clarity, feedback, consistency | ui (heuristic review) | Studies with real users are a **gap** |
| | Accessibility | User-facing UI | accessibility | — |
| | Compatibility | Several supported browsers, devices or operating systems | browser, responsive | — |
| | Reliability | Intermittent behaviour, or a dependency that can fail | reliability (repeated runs, simulated failures), root-cause (cause) | Endurance under traffic stays a **gap** |
| | Recovery | Interrupted flows: refresh, network loss, session expiry, retry | edge-case | — |
| | Backup and disaster recovery | Data that cannot be recreated; a recovery target exists | backup-recovery | A separate restore target is needed. Real failover is only observed in a drill of its owner |
| | Localization | More than one language or locale (dates, numbers, currency) | language | — |
| **F. UI** | Responsive / cross-browser / visual regression | Several viewports / browsers / an approved baseline | responsive / browser / visual | Visual comparison needs a baseline |
| | UI/UX, RTL, theme | Any UI / RTL languages / themes | ui / language / theme | — |
| | Navigation, page and action coverage | Menus, links, back and forward; "test everything" | page-coverage; edge-case for navigation mid-flow | — |
| **G. Specialised** | Risk-based | Always | This skill (§4.1) | — |
| | Configuration | Behaviour depends on settings, feature flags, plans or tenants | functional or calculation per relevant setting | Shared settings need authorisation and run sequentially (sqa-core-rules §7) |
| | Migration | Data moved or schema changed | data-migration (counts, sums, values, relations, way back), then data-integrity | Without a before-snapshot it is Blocked |
| | Search and filtering | Lists that users search, filter or sort | functional (behaviour), data-integrity (matching records) | No separate skill needed |
| | Dates and time zones | Dates, deadlines, several time zones | calculation (values), edge-case (flows), language (formats) | No separate skill needed |
| | Installation | An installable product (mobile app, desktop app, plugin, self-hosted) | **Gap** | — |
| | Edge case | Business-rule corner cases on risky flows | edge-case | — |

**Evidence is not a method or a phase.** The Issue Evidence Workflow (sqa-evidence-integrity §1) runs for every confirmed issue during every method (sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking).

**Pairs that are often confused:**
| Pair | Difference |
|---|---|
| Smoke vs sanity | Smoke: every new build, broad and shallow, asks "is this build testable at all?" Sanity: after a small change, narrow, asks "does the changed area work well enough to test deeper?" |
| Retesting vs regression | Retesting repeats one bug's original steps after its fix. Regression checks *other* features that worked before and that the change could have broken. |
| Integration vs end-to-end | Integration checks one boundary (UI ↔ API, panel ↔ panel). End-to-end checks a whole user journey across all of them. |
| Functional vs acceptance | Functional testing checks against the specification. Acceptance testing checks against the acceptance criteria, which the business accepts. |

### 4.4 Sequence rules
Build the sequence from the dependencies of the selected methods, never from a fixed list. The reference order below is adapted per feature, and steps whose methods were not selected are skipped:
1. Static review of requirements and rules (Questions raised early)
2. Facts, risk level, method selection (this skill)
3. Test design for the selected methods (each executing skill; sqa-test-analyst in a team)
4. Smoke on the build
5. Retesting of the fixes in this build, then sanity around them
6. Functional tests, positive and negative, with the selected techniques
7. API and integration tests. Run them before or alongside step 6 when the UI depends on an unproven API or the backend risk is Critical.
8. Data integrity and storage validation
9. Edge cases and exploratory sessions
10. UI/UX, accessibility and compatibility matrices
11. Performance and security, when selected
12. Regression around the changes
13. Coverage analysis (sqa-test-coverage)
14. Summary and release recommendation (hero §13)

**Hard dependencies (always hold):**
- **Smoke:** if smoke fails, only the blocker is investigated. Everything else is Blocked, and the build is reported as not testable.
- **Retesting:**
  - needs the fix deployed in the environment under test (record the build); otherwise the verdict is Cannot Verify;
  - on a build with fixes, retesting comes before regression (sqa-core-rules §6), and the regression scope includes the fixed areas. The checks the retest already ran around each fix are recorded and not repeated (`sqa-agent-coordination §5` rule 13).
- **Prerequisites:**
  - role accounts are verified before role and cross-role tests;
  - the page and action inventory exists before full-coverage work;
  - an approved baseline exists before visual comparison;
  - the rules are agreed before calculation or decision-table expected values.
- **Data integrity** follows the write it checks. Observe the other roles' and systems' views right after each write (the live check), then run a final pass for exports, reports, balances and re-login.
- **Run sequentially** (hero §8):
  - methods that write shared data or change shared settings or per-account preferences;
  - performance measurements.
- **Run in parallel**, within sqa-cpu-guard limits:
  - read-only checks on different pages and independent modules;
  - write flows, but only on separate reserved data (accounts, records, products) that no other step touches: the sqa-test-data-manager registry in a team. Otherwise they run sequentially.
- **Within one risk level, fail fast:** steps that gate other steps or decide the release go first, so developers get the most time to fix.
- **No repeats:** a method already completed on the same build and scope is not repeated (cite its report). Repeat it only when the build or the scope changed.
- **Downstream of a verdict:** a step whose test data or expected values depend on a fix waits for that fix's retest verdict. If the fix fails, the step either runs with its results marked unreliable or is re-run on the next build.

**Security order:** read before you probe. Static and passive checks come first, then access and sign-in, then input probes, then business logic. Each security method waits for the threat model and the scope gate.

**Time box.** When the selected methods do not fit the time available, cut from the bottom:
- Low before Medium before High;
- within a level, matrix variants beyond the sample and exploratory sessions beyond the first one on a Critical flow are cut before core checks.

Never cut smoke, this build's retests, the critical workflows or the minimum depth of Critical items. If those alone do not fit, say that the time box cannot support a release decision. Every cut is an exclusion with the reason *time box*, and a named risk in the final assessment.

### 4.5 Application type and business domain (starting points)
Name both from evidence, and use the rows to ask the right questions. A row adds methods to consider. It never adds a method without a fact from this application.

| Application type | Look at first |
|---|---|
| Web application with roles | Access matrix, core journeys, sessions, forms, compatibility |
| Multi-tenant SaaS | Tenant isolation, plans and limits, exports, audit trail |
| API or integration platform | Contract, versions, protected fields, limits, webhooks, reliability |
| Mobile app | Storage on the device, links, permissions, offline and reconnect, old versions of the API |
| Real-time application | Order, duplicates, reconnect, receivers |
| Static or content site | Content, links, responsive, accessibility, headers. No session or business-logic tests |

| Business domain | Typical risks → methods |
|---|---|
| Shop, marketplace, delivery | Price, coupon, stock, refund, commission → calculation, business-logic security, data integrity, seller isolation |
| Payment, wallet, accounting, ERP | Wrong or double postings, approvals, history → calculation, decision table, audit trail, concurrency, backup and restore |
| Booking, rental, ride | Double booking, time zones, cancellation → state transition, edge cases, real-time, notifications |
| Health, HR, education | Personal data, access by role, history → access matrix, data exposure, audit trail, accessibility |
| CRM, support, community | Text from strangers, files, messages → injection, upload security, notifications |

Risk (§4.1) decides the depth. Running every method on every application is a planning mistake, not thoroughness.

## 5. Validation rules
1. Every selected method cites a fact (§4 steps 1–2). No fact, no method; no method is selected just because a skill exists.
2. Every selected method maps to an installed skill whose scope was checked, or is reported as a capability gap. Nothing is shown as executed by this skill.
3. The feature's critical workflows are never excluded, and the minimum depth of its risk level (§4.1) is met.
4. Smoke and sanity, and retesting and regression, appear only with their own triggers (§4.3 pairs).
5. Required considerations:
   - positive, negative, boundary and edge scenarios for every feature with inputs;
   - integration and data integrity whenever data crosses components;
   - roles whenever there is more than one role;
   - regression impact whenever something changed.
6. Every exclusion has one of the reasons in §4 step 7.
7. One executing skill per check: two selected rows never run the same check through different skills (owners in hero §5).
8. The report is a plan. Statuses come only from execution (sqa-core-rules §2), and planned coverage is never reported as achieved.
9. Earlier reports and execution history are reused; completed work is not repeated without a changed build or scope.
10. Unknown rules are Questions, never assumptions.

## 6. Dependencies
- **sqa-hero:** invokes this skill first (§6), turns its sequence into the §8 plan, and coordinates the execution.
- **The executing skills** in §4.3: their descriptions, or their full SKILL.md, confirm each mapping.
- **sqa-regression-test:** the smoke set, the retest workflow and impact-based regression.
- **sqa-test-coverage:** after execution, it measures coverage against this skill's planned checklist.
- **sqa-cpu-guard:** the limits of every parallel group.
- **Team runs:**
  - sqa-architect applies this skill per module (risk scores, levels, techniques);
  - sqa-test-planner turns the result into the Test Execution Plan;
  - sqa-test-analyst designs test cases with the selected techniques.

## 7. Output format
Present the report **before testing starts**. Write it to `artifacts/reports/testing-strategy-<YYYYMMDD>.md`, with `-<taskID>` in an agent task. sqa-architect puts it into its test-strategy file instead.
```
### Testing Strategy Report
Project: · Module: · Feature: · Testing objective: · Application type (evidence): · Build / environment:
Risk level: <Critical/High/Medium/Low> (L <n> × I <n> = <n>; floor: <category or none>)
Critical workflows: …   Failure points: …   Questions: …

### Selected Testing Methods
| Method | Why selected (fact) | When to execute | Priority |

### Execution Sequence
| Step | Testing activity | Required skill | Depends on | Parallel group / sequential reason |

### Excluded Methods
| Method | Reason for exclusion |

### Capability Gaps
| Method | Why needed | Missing capability | Recommendation |

### Coverage Checklist (planned)
- [ ] Core functionality   - [ ] Positive scenarios   - [ ] Negative scenarios   - [ ] Boundary and edge cases
- [ ] Business logic       - [ ] Integration          - [ ] Data integrity       - [ ] Permissions
- [ ] Regression impact    - [ ] UI/UX                - [ ] Compatibility
- [ ] Performance (if applicable)   - [ ] Security (if applicable)
```
- Adapt the checklist: mark items that do not apply `N/A – <reason>`, and add the feature's own items.
- Boxes are ticked only from executed results (sqa-test-coverage), never at planning time.
- Write `None` in an empty section instead of dropping it.

**Short form** for a narrow task (one retest, one screen, one endpoint): the header lines, then one table and one exclusion line.
```
| Step | Method | Why (fact) | Skill | Depends on |
Excluded: <method – reason>; …
```
Smoke for a narrow task: reuse the smoke of the same build when one exists. Otherwise run a minimal path check first: log in and reach the screen.

## 8. Limitations and safety
- This skill decides and plans. It never executes a test or sets a result.
- A decision is only as good as its facts. Inferred facts are labelled, and a fact that later proves wrong reopens the rows that depend on it.
- Methods marked **gap** in §4.3 have no executing skill: white box, load and stress, endurance under traffic, installation, causing a real failover, penetration testing, compliance audits, user studies and UAT. They are reported as gaps, never as covered.
- Security methods stay within the authorised scope in run-context. Shared settings and production writes need written authorisation (sqa-core-rules §7).
- No technology is assumed; the application type and stack come from evidence.

## 9. Example
**Task:** a new build of a multi-role web shop (admin, vendor and customer panels) fixes BUG-031 (a coupon is applied twice for a two-vendor cart). It also adds vendor partial refunds on delivered orders: refunds over 50% of the order total need admin approval, and the customer sees Requested / Approved / Rejected / Refunded. Release is tomorrow.

**Risk:** Critical. The floor applies because the feature moves money, and the score is L 3 (new code) × I 3 = 9.

| Step | Testing activity | Required skill | Depends on | Parallel group / sequential reason |
|---|---|---|---|---|
| 1 | Smoke on the build | regression (smoke set) + functional | — | Alone: gates everything |
| 2 | Retest BUG-031, then sanity and regression of coupons and checkout totals | regression (+ calculation) | 1 | Lane B: its own reserved carts and coupons |
| 3 | Role accounts verified | permission | 1 | Lane A, read-only |
| 4 | Refund API: contract, codes, error bodies (this creates refunds) | api | 3 | Lane A: its own reserved orders |
| 5 | Refunds positive and negative: a decision table (amount band × approval × role) and BVA on the amount (0, 0.01, 50% ± 0.01, total, total + 0.01). After each write, check status and amounts in the admin, vendor and customer panels | functional + calculation + data-integrity | 4 | Lane A, sequential: writes orders |
| 6 | Vendor refunds only their own orders; a vendor cannot approve; a customer cannot call the approve endpoint | permission | 5 | Lane A, sequential |
| 7 | Status transitions, valid and invalid (refund an undelivered order, approve twice, refund after Rejected) | functional + edge-case | 5 | Lane A, sequential |
| 8 | Refunds on two-vendor coupon orders | functional + calculation | 2 (its verdict), 5 | Waits for BUG-031's verdict |
| 9 | Final data pass: vendor balance, commission, exports, re-login | data-integrity + calculation | 7, 8 | Sequential |
| 10 | Double submit, refresh mid-approval, two admins approving at once | edge-case | 9 | Sequential |
| 11 | Refund screens: UI states, viewports | ui + responsive | 5 | Read-only, parallel with 6–10 |
| 12 | Regression of the rest of the impact: order history, payouts, reports | regression | 2, 10 | Last |
| 13 | Coverage against the checklist | test-coverage | 12 | — |

Lanes A and B run in parallel only because each has its own reserved accounts and orders.

- **Excluded:**
  - load and stress: not authorised, and no capability (sqa-core-rules §7);
  - visual regression: the refund screens have no baseline;
  - migration and installation: nothing to migrate or install in this build (*inferred* from the release notes; confirm);
  - UAT: done by business users after QA sign-off.
- **Questions:**
  - Is exactly 50% "over 50%"?
  - Is the limit per refund or cumulative?
  - Is commission reversed on partial refunds?

  The decision-table cells that depend on them stay Blocked until answered.

**A different feature, a different sequence:** editing the profile name and photo. Risk is Medium (L 2 × I 2 = 4).
1. Smoke.
2. Functional positive and negative, with EP and BVA (name length, image type and size).
3. ui, responsive and language, in parallel and read-only.
4. Data integrity only if the name also appears on orders or reviews.
5. Regression only if this build changed the profile.

Decision tables and state transitions are excluded: the feature has no combined rules and no statuses.

## 10. Quality criteria
- The report existed before execution, and was updated when the facts changed.
- Every selected method cites a fact, and every exclusion has a reason.
- Every method maps to a checked skill, or appears as a capability gap.
- The sequence respects the hard dependencies, and every parallel group shares no data and stays within the CPU limits.
- Features with different risk got different depth and order.
- Smoke and sanity, and retesting and regression, were each used with their own trigger.
