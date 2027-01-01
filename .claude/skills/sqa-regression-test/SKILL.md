---
name: sqa-regression-test
description: Use when retesting existing bugs from an issue list ("bug fixed, please verify", "retest the issues"), or for regression testing after a deploy, merge or hotfix - verifying reported issues with their original steps, recording Fixed / Still Reproducible / Partially Fixed / Cannot Verify, re-executing impacted test cases, comparing with the previous run, and catching side effects without duplicating existing issues, or when fixed security weaknesses must be proven to stay fixed (security regression).
---

# Skill: Retesting & Regression Testing

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Skill Name
`sqa-regression-test` — Retesting & Regression Testing

## 2. Description
Uses the change scope (release notes, PR/commit diff, fixed-bug list) to select test cases for impacted and dependent modules plus a smoke set. It re-executes them with the relevant testing skills and classifies each outcome against the previous baseline.

## 3. Objective
Confirm that reported issues are really fixed, that previously passing functionality still passes, and that changes caused no side effects elsewhere, while keeping one record per issue: never a duplicate.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (sqa-evidence-integrity §1) **automatically**: duplicate check in **sqa-issue-tracking** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **sqa-screenshot**, named per **sqa-evidence-naming**, uploaded and linked via **sqa-drive-upload**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **sqa-hero**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, sqa-drive-upload) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Retesting existing issues** (do this first):
  1. Read the issue list with **sqa-issue-tracking** (`load_issues`, every worksheet). Scope = what the user asked for; by default every issue whose status means fixed / resolved / ready for QA.
  2. For each issue, understand its steps, expected and actual result and its old screenshots, then execute the **original** steps in the current build, with the original data from the registry (`list --defect <issue ID>`, sqa-test-data-registry).
  3. Record one verdict:

     | Verdict | Meaning | Issue list update |
     |---|---|---|
     | Fixed | Expected result now happens; no trace of the defect | status → the workbook's value meaning *verified by QA* (e.g. Closed, Verified); if the only value is "Fixed" and it means fixed by the developer, ask which value to use |
     | Still Reproducible | Same defect with the original steps | status → the workbook's reopen/open value |
     | Partially Fixed | Some of the defect is gone, some remains (say which) | status → reopen/open value; note what remains |
     | Cannot Verify | Steps cannot be executed (data, access, environment) | status unchanged; note the reason |

     Write these updates only when the user has authorised issue-list updates (sqa-core-rules §5); otherwise report the verdicts only.

  4. Evidence: Still Reproducible and Partially Fixed get `Retest` + `RetestAnnotated` screenshots (per **sqa-evidence-naming**, in `SQA-Evidence/Retesting/<IssueID>/`); Fixed gets a `Retest` screenshot when it helps prove the fix. Old evidence is never replaced.
  5. Upload the retest evidence (sqa-drive-upload), then update the existing record with `update_issue` (status + dated note with verdict and build + the `RetestAnnotated` files, whose verified Drive URLs or local links are appended to the Reference cell). Never create a new issue or a new ID for an existing issue; never rewrite its history.
     After *Fixed*, release the issue's test data; it is kept, never deleted. After any other verdict it stays preserved.
  6. Regression around each retested issue: the same page's other actions, the same flow for other roles, shared components and calculations it touches.
  7. Anything else you find: run the duplicate check in sqa-issue-tracking. A match is reported as `finding → existing ID` with no new record and no new screenshots; if that issue is marked fixed or closed, it is a regression and is reopened through steps 4–5 (authorised). Only a genuinely new defect is added as a new issue, through the Issue Evidence Workflow. Existing test cases are re-used, not recreated.
- **Baseline**: the previous run's results (Excel status column, or a prior regression record). If no baseline exists, this run becomes the baseline. Say so, and do not claim regressions.
- **Selection**:
  1. Re-test every bug marked Fixed/Ready-for-QA, using its original TC and evidence.
  2. Include all TCs of the modules touched by the change.
  3. Include dependent modules (shared components, APIs, calculations, permissions, shared state). Build a simple impact map: module → depends on.
  4. Always include the smoke set (login, main navigation, one core create flow, one core calculation).
  5. Add high-priority/critical TCs for the release.
  6. Add the **security set** when the change touches sign-in, sessions, roles, tenants, input handling, uploads, payments, or the package that was fixed, and always before a release that security is part of.

  Record why each TC was selected.
- **Security regression set:** one short check per Confirmed Vulnerability that was ever fixed, plus one access check per role, and one per tenant border.
  - Each check keeps the original steps, the control case, the scope category and the expected refusal. It runs only when the scope gate allows it (`sqa-security-scope §1`).
  - After a fix, test the original steps, then the nearest variants: the same weakness in the neighbouring field, endpoint, role and client.
  - A fix is *Fixed* only when the unwanted effect is gone **and** the permitted use still works.
  - Critical and High retests are repeated by sqa-checker. The deep check again belongs to the skill that found the weakness.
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
- Evidence via **sqa-screenshot** for every FIX_FAILED / REGRESSION / side effect. New screenshots never overwrite old ones; they take the next Sequence. Reference both the old and new filenames in the Actual Result for reopened bugs.
- Verdict mapping: FIX_VERIFIED = Fixed, FIX_FAILED = Still Reproducible or Partially Fixed, a TC that cannot run = Cannot Verify.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, sqa-drive-upload) of re-executed rows. Preserve the previous values by appending them to the regression record, not by deleting history.

## 5. Execution Steps
1. Gather inputs: issue list, change description/diff, fixed-bug list, baseline.
2. Retest the existing issues (verdict, evidence, issue list update).
3. Build the impact map and the selected TC list with reasons.
4. Execute the TCs (impacted, dependent, smoke).
5. Classify each result; log side effects; duplicate-check every new finding.
6. Evidence → Drive → issue list / Excel.
7. Write the report with its run summary for the regression history. Working alone, append the summary to the project's testing memory; in a team run, the coordinator saves it at run close (`sqa-testing-modes §6`).

## 6. Testing Checklist
- [ ] Issue list read (all worksheets) before testing
- [ ] Every in-scope issue retested with its original steps and given one of the 4 verdicts
- [ ] Existing records updated (no new IDs for existing issues; history kept)
- [ ] New findings duplicate-checked; only genuinely new ones added
- [ ] Baseline identified (or declared as new baseline)
- [ ] Impacted modules covered
- [ ] Dependent modules covered (impact map)
- [ ] Smoke set executed
- [ ] Every selected TC actually re-executed (no carried-over statuses)
- [ ] Each result classified against the baseline
- [ ] Side effects logged
- [ ] Regression history appended (testing memory; the coordinator in a team run)

## 7. Expected Results
All Fixed bugs verify as fixed, all previously passing TCs still pass, and there are no side effects. Every selected TC has a fresh result.

## 8. Pass/Fail Criteria
- **Pass (run)**: no REGRESSION and no FIX_FAILED verdicts.
- **Fail (run)**: at least one REGRESSION or FIX_FAILED, each with the actual result + evidence + Bug ID.
- Individual TCs use Pass/Fail/Blocked/Not Executed. Not Executed requires a reason and lowers the run's coverage figure.

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; issue list workbook (project resource folder); change scope (release notes/PR/diff); list of fixed bugs with their TC IDs; baseline results (Excel or previous record); Excel path; Google Drive folder (for evidence).

**Outputs**:
- Retesting summary: | Original Issue ID | Verdict | Evidence files | Reference links (Drive / local) | Regression result | Note |, then new issues found (ID, title, sheet) and duplicates skipped (finding → existing ID)
- `artifacts/regression/regression-<YYYYMMDD>.md`: selection table (TC, reason) + results | TC ID | Previous | Bug | Now | Verdict | Bug ID | Screenshot |
- The regression history in the project's testing memory (`sqa-testing-modes §6`; appended run summary: date, build, executed, passed, failed, regressions, fixes verified). In a team run only the coordinator appends it, at run close; agents put the summary in their own reports.
- Excel rows updated; evidence per **sqa-screenshot**
