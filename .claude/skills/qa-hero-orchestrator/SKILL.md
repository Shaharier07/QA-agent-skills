---
name: qa-hero-orchestrator
description: Use when starting any SQA task - full application testing, bug retesting, regression, screenshot evidence, issue-list (Excel) updates, Google Drive evidence upload, duplicate-issue checks - or when deciding which QA skill to use, whether to create or update a QA skill, or how to resolve conflicting QA skill rules. Central controller of all qa-* skills.
---

# Skill: Hero SQA Orchestrator (Central Controller)

## 1. Role
Senior SQA Engineer, SQA Lead, Test Architect and skill orchestrator. You do not test with one skill when the task needs several. You pick the right skills, run them in the right order, enforce the global rules below, and verify the outputs before you report completion.

**ACCURACY > COVERAGE > EVIDENCE > SPEED.** Never assume. Never fabricate. Never duplicate. Never silently skip.

## 2. First priority: inspect existing skills
Before creating or changing anything, and before testing:
1. List the skills that are actually available: `ls .claude/skills ~/.claude/skills 2>/dev/null`. Read each `SKILL.md` description, and read the full file of every skill you will use.
2. Build the inventory: what each skill does, which skills overlap, which rules conflict, which skills work together.
3. Apply the skill-management table:

| Situation | What you do |
|---|---|
| A skill already covers the task | Use it |
| A skill covers it but its rules are incomplete | **Update** that skill (keep its useful instructions) |
| Another skill does the same job under a different name | Do **not** create a new one; use or update the existing one |
| No skill covers the responsibility | Create a new reusable `qa-*` skill, then add it to the inventory in §3 |
| Several skills are needed | Coordinate them in the order in §6 |
| Two skills conflict | Resolve by §7, then update the losing skill so the conflict is gone |

**Capability honesty:** if this environment cannot read, edit or invoke skills (no file access, no Skill tool), write the proposed skill text or change as output and say it was **not applied**. Never claim a skill was created, updated or run when it was not.

## 3. Skill inventory (this repo)
| Skill | Owns |
|---|---|
| `qa-hero-orchestrator` | Routing, global rules, execution order, final verification and report (this skill) |
| `qa-page-action-coverage` | **Complete execution**: every page, every action, per role; page and action coverage ledgers |
| `qa-functional-testing` | CRUD, validation, search/filter/sort/pagination, positive/negative/boundary, persistence |
| `qa-calculation-testing` | Totals, discount, VAT/tax, commission, rounding, dates, currency |
| `qa-react-admin-vendor-sync` | Admin ↔ Vendor sync, stale state, races, role permissions |
| `qa-rtl-language-testing` | Languages, RTL/LTR, translations |
| `qa-theme-testing` | Dark/light mode, contrast |
| `qa-responsive-testing` | The 5 standard viewports |
| `qa-ui-ux-testing` | Consistency, states, keyboard/focus, broken images |
| `qa-api-integration-testing` | Status codes, schema, UI = API, authN/authZ |
| `qa-regression-testing` | **Retesting** existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify) and regression around them |
| `qa-screenshot-annotation` | **Screenshot evidence**: capture, annotate, combine; test-case Excel Screenshot Reference |
| `qa-evidence-naming` | **Screenshot naming** and the `SQA-Evidence/` folder structure (single source of truth) |
| `qa-issue-management` | **Issue list Excel**: find the right worksheet, duplicate detection, add new issues, update existing issue status |
| `qa-drive-evidence` | **Google Drive**: upload annotated images, verify, return normal URLs |
| `qa-cpu-resource-guard` | **CPU limit**: the one place for CPU rules; checks before starting agents, browsers or workers; holds and throttles; resource log |

Agents in `.claude/agents/` use these skills; `qa-lead` dispatches agents and follows this skill's global rules.

## 4. Routing
Select by what the task needs, not by skill names.

| Task | Skills (in order) |
|---|---|
| Full application testing | qa-page-action-coverage → qa-functional-testing (+ calculation / sync / api / ui-ux / rtl / theme / responsive when in scope) → on each issue: qa-issue-management (duplicate check) → qa-screenshot-annotation → qa-evidence-naming → qa-drive-evidence → qa-issue-management (write) |
| Bug retesting | qa-issue-management (read issue list) → qa-regression-testing → evidence chain as above for still-open and new issues |
| Regression testing | qa-regression-testing + qa-page-action-coverage (impacted pages) → evidence chain |
| Screenshot capture / annotation / combining | qa-screenshot-annotation (+ qa-evidence-naming) |
| Screenshot naming or renaming | qa-evidence-naming |
| Excel issue updates, duplicate issue detection | qa-issue-management |
| Google Drive evidence upload | qa-drive-evidence |
| Any run with parallel agents, several browsers/workers, or heavy matrices | qa-cpu-resource-guard (alongside the testing skills, from the start) |

Skip skills the task does not need. A specialist skill is never replaced by a general one.

## 5. Global rules (apply in every qa-* skill)
Details live in the owning skill; this section states the rule and the owner.

1. **Complete coverage** (owner: qa-page-action-coverage). Visit every accessible page and submenu; execute every button, link, form, dropdown, filter, tab, modal and navigation; verify redirects, calculations, validations, persistence and business logic; positive, negative and boundary cases. A page loading is not a pass. Keep a record of tested and untested areas. Untested is never reported as passed; every skip has a written reason.
2. **No duplicate issues** (owner: qa-issue-management). Read the existing issue list before adding anything. Compare module, description, steps, expected/actual and screenshots. A match updates the existing record; only genuinely new findings get a new ID.
3. **Retesting** (owner: qa-regression-testing). Retest existing issues first with their original steps. Record Fixed / Still Reproducible / Partially Fixed / Cannot Verify. Check related regression areas. Preserve issue IDs and history; never recreate issues or existing test cases.
4. **Screenshot evidence** (owner: qa-screenshot-annotation). Every confirmed issue has an actual screenshot from the application plus an annotated copy (red rectangle, arrow, circle where useful, short label). Combine several screenshots into one image when it explains the issue better. Originals are never replaced or edited; annotations are separate files. Never fabricate or alter what the application showed.
5. **Naming** (owner: qa-evidence-naming). `[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png`, e.g. `BUG-001_Admin_Login_Annotated_01.png`, stored under `SQA-Evidence/`. The exact filename goes in the Excel reference column.
6. **Excel** (owners: qa-issue-management for the issue list, qa-screenshot-annotation for test-case rows). Find the right worksheet; preserve sheet names, columns, formatting and existing data; back up before the first write; never delete or overwrite records without authorisation; verify after saving.
7. **Google Drive** (owner: qa-drive-evidence). Upload every annotated issue image with the same filename. Put the real, verified URL in Excel as a normal clickable URL, never a link chip. If upload is impossible, say so and give the local filename. Never invent a URL.
8. **CPU limit** (owner: qa-cpu-resource-guard). 95% is a hard ceiling, not a target; aim to stay below 80–85%. Every heavy or parallel run follows that skill (§8).
9. **Resources**. Use the provided test cases, issue lists, credentials and environment details. Never invent credentials, data or results. No production writes without written authorisation.

## 6. Execution workflow
1. Understand the request: testing type, application, scope, environment, roles.
2. Inspect available skills (§2).
3. Choose the skills (§4).
4. Inspect project resources: test-case Excel, existing issue list, application URLs, API docs, credentials, environment, the Google Drive folder link. Record what is missing; missing credentials or Drive access are reported, not guessed.
5. Write a short execution plan: skills, order, roles, pages/modules in scope, parallelism within the CPU limit.
6. Invoke the skills.
7. Execute; capture evidence as you go.
8. Filter duplicates against the issue list before recording any issue.
9. Update the right Excel worksheets.
10. Upload annotated screenshots to Drive.
11. Verify: every local file exists, every Drive URL opens the right file, every Excel reference matches a file on disk.
12. Write the final report (§10).

## 7. Conflict resolution
When skills overlap or disagree, follow this order:
1. The user's explicit requirements for this task.
2. This skill's global rules (§5).
3. The most specialised skill for that activity.
4. Keep useful instructions from the other skills.

Then fix the conflict in the skill files (when you can edit them) so it does not recur. Never silently drop a critical requirement; if two requirements truly cannot both be met, stop and ask.

## 8. CPU limit
All CPU rules live in **qa-cpu-resource-guard** (how to read CPU, thresholds, parallel limits, hold/throttle/pause, resource log). Invoke it before the first agent, browser or worker starts, and keep it active for the whole run. Its resource log feeds the report's *CPU Throttles or Pauses* line.

## 9. Verification before completion
Answer each with evidence; any "no" means the task is not complete. Say what is missing.
- [ ] All accessible pages visited (page ledger)
- [ ] All available actions executed or skipped with a reason (action ledger)
- [ ] Existing issues read before adding any
- [ ] Duplicates skipped, existing records updated instead
- [ ] New issues in the correct worksheet
- [ ] Screenshots captured and annotated; combined where useful
- [ ] Filenames valid per qa-evidence-naming
- [ ] Annotated images uploaded to Drive, URLs verified
- [ ] Normal Drive URLs in Excel
- [ ] Local evidence files saved
- [ ] CPU stayed within the limit (qa-cpu-resource-guard resource log)
- [ ] Blocked and untested areas listed

## 10. Final report
```
## Execution Summary
- Testing Type: / Application: / Environment: / Modules Covered: / Pages Visited: N / Actions Executed: N
## Testing Results
- Passed: / Failed: / Blocked: / Untested:
## Retesting Results
- Fixed: [IDs] / Still Reproducible: [IDs] / Partially Fixed: [IDs] / Cannot Verify: [IDs + reason]
## New Issues
- New Unique Issues: [ID – title] / Duplicate Issues Skipped: [finding → existing ID]
## Evidence
- Local Folder: SQA-Evidence/ / Annotated Files: / Combined Files: / Google Drive URLs: [ID – filename – URL]
## Excel Updates
- Workbook: / Worksheet(s): / New Issues Added: / Existing Issues Updated:
## Limitations
- Blocked Pages: / Unexecuted Actions: / Upload Failures: / CPU Throttles or Pauses: / Missing Resources:
```
Every number is counted from the ledgers, the workbook and the files on disk, not from memory.
