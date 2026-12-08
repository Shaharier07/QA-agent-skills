---
name: qa-regression-testing
description: Regression testing after code changes - select impacted and dependent modules, re-execute existing test cases, verify previously fixed bugs, compare against the previous run's results, detect unexpected side effects, and keep a regression execution record. Use after a deploy, merge, hotfix or "bug fixed, please verify".
---

# Skill: Regression Testing

## 1. Skill Name
`qa-regression-testing` — Regression Testing

## 2. Description
Uses the change scope (release notes, PR/commit diff, fixed-bug list) to select test cases for impacted and dependent modules plus a smoke set. It re-executes them with the relevant testing skills and classifies each outcome against the previous baseline.

## 3. Objective
Confirm that fixes really work, that previously passing functionality still passes, and that changes caused no side effects elsewhere.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every issue has evidence: original + annotated screenshot via **qa-screenshot-annotation**. If that skill is unavailable, save the untouched screenshot to `artifacts/screenshots/original/` and an annotated copy (red rectangle, arrow, short description, page/component) to `artifacts/screenshots/annotated/`, both named `TC_ID_Module_IssueType_Viewport_YYYYMMDD.png` (suffix `_02`, `_03`… instead of overwriting), and write the exact filename(s) into Excel.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Baseline**: the previous run's results (Excel status column, or a prior regression record). If no baseline exists, this run becomes the baseline. Say so, and do not claim regressions.
- **Selection**:
  1. Re-test every bug marked Fixed/Ready-for-QA, using its original TC and evidence.
  2. Include all TCs of the modules touched by the change.
  3. Include dependent modules (shared components, APIs, calculations, permissions, shared state). Build a simple impact map: module → depends on.
  4. Always include the smoke set (login, main navigation, one core create flow, one core calculation).
  5. Add high-priority/critical TCs for the release.

  Record why each TC was selected.
- **Execute** each selected TC with the appropriate skill (functional, calculation, sync, RTL, theme, responsive, UI/UX, API). Never copy the previous status forward. A status counts only if it was re-executed in this run.
- **Classify** each result:

  | Previous | Bug state | Now | Verdict |
  |---|---|---|---|
  | any | Fixed | Pass | FIX_VERIFIED |
  | any | Fixed | Fail | FIX_FAILED → reopen bug with new evidence |
  | Pass | – | Fail | REGRESSION (new bug, linked to the change) |
  | Fail | Open | Pass | NOW_PASSING → verify the bug was really addressed |
  | Fail | Open | Fail | KNOWN_OPEN |
  | Pass | – | Pass | STABLE |

- **Side effects**: during execution, note any unexpected behaviour outside the TC's assertions (new console errors, layout shift, changed totals, new network errors) and log it as a new defect.
- Evidence via **qa-screenshot-annotation** for every FIX_FAILED / REGRESSION / side effect. New screenshots never overwrite old ones; the new filename gets a suffix (`_02`). Reference both the old and new filenames in the Actual Result for reopened bugs.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference of re-executed rows. Preserve the previous values by appending them to the regression record, not by deleting history.

## 5. Execution Steps
1. Gather inputs: change description/diff, fixed-bug list, baseline.
2. Build the impact map and the selected TC list with reasons.
3. Execute the TCs (fix verifications first, then impacted, dependent, smoke).
4. Classify each result; log side effects.
5. Evidence → reopen/raise bugs → Excel.
6. Append the run to the regression history and write the report.

## 6. Testing Checklist
- [ ] Baseline identified (or declared as new baseline)
- [ ] Every Fixed bug re-tested with its original steps
- [ ] Impacted modules covered
- [ ] Dependent modules covered (impact map)
- [ ] Smoke set executed
- [ ] Every selected TC actually re-executed (no carried-over statuses)
- [ ] Each result classified against the baseline
- [ ] Side effects logged
- [ ] Regression history appended

## 7. Expected Results
All Fixed bugs verify as fixed, all previously passing TCs still pass, and there are no side effects. Every selected TC has a fresh result.

## 8. Pass/Fail Criteria
- **Pass (run)**: no REGRESSION and no FIX_FAILED verdicts.
- **Fail (run)**: at least one REGRESSION or FIX_FAILED, each with the actual result + evidence + Bug ID.
- Individual TCs use Pass/Fail/Blocked/Not Executed. Not Executed requires a reason and lowers the run's coverage figure.

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; change scope (release notes/PR/diff); list of fixed bugs with their TC IDs; baseline results (Excel or previous record); Excel path.

**Outputs**:
- `artifacts/regression/regression-<YYYYMMDD>.md`: selection table (TC, reason) + results | TC ID | Previous | Bug | Now | Verdict | Bug ID | Screenshot |
- `artifacts/regression/history.md` (appended run summary: date, build, executed, passed, failed, regressions, fixes verified)
- Excel rows updated; evidence per **qa-screenshot-annotation**
