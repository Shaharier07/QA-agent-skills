---
name: qa-functional-testing
description: Use when asked to test a feature, form, module or CRUD flow - functional testing of application features: CRUD, forms and field validation, search, filter, sort, pagination, positive/negative/boundary cases, data persistence after refresh, and success/error messages.
---

# Skill: Functional Testing

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `evidence-rules §5`.

## 1. Skill Name
`qa-functional-testing` — Functional Testing

## 2. Description
Verifies that each feature does what its requirement or acceptance criteria say. Covers CRUD, form validation, search/filter/sort/pagination, export/import where present, messages, and persistence. Uses positive, negative, boundary and edge-case data.

## 3. Objective
Detect functional defects: wrong behaviour, missing validation, data not saved/updated/deleted, incorrect search/filter/sort results, misleading messages, and data lost after refresh.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- Derive test conditions from the Excel test cases, requirements or acceptance criteria. If none exist, derive them from UI labels and field constraints (required markers, `min`/`max`/`maxlength`/`pattern`, types) and say that you did so.
- For each input, apply the data design techniques:
  - **Equivalence classes** (valid / invalid)
  - **Boundary values** (min−1, min, min+1, max−1, max, max+1)
  - **Edge cases** (empty, whitespace only, very long strings, unicode/Arabic/emoji, leading zeros, decimals where integers are expected, negative numbers, `<script>`/SQL meta-characters as plain text, duplicate values, past/future dates, leap day)
- Scenario-level edge cases (repetition, interruptions, network loss, invalid state transitions, rule combinations) belong to **qa-edge-case-discovery**; cross-view data correctness after a write belongs to **qa-data-integrity-testing**.
- CRUD: Create → verify it appears in the list/detail → **refresh** → verify it is still there → Update → refresh → verify → Delete → refresh → verify it is gone (and gone from dependent views). The Delete step is a test of the delete function: it needs the deletion authorisation and an entity created for it (`test-data-retention §7`); otherwise it is confirm-only and reported as Blocked. All other records are registered and kept.
- Search/filter/sort/pagination: verify the result set is correct against known data, filters combine correctly, sort is correct on ties and nulls, page counts/totals match, and state survives page change and back-navigation where expected.
- Messages: the exact success/error text appears, it is attached to the right field, it is accessible (role=alert/status), and it clears once the input is corrected.
- Use only test data you created. Never modify production data without explicit written authorisation; if unauthorised, mark write cases Blocked with the reason.
- Every Fail needs the actual result plus evidence via **qa-screenshot-annotation** (actual + annotated, named per **qa-evidence-naming**).
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence). Preserve everything else.

## 5. Execution Steps
1. Select the feature/test cases in scope; list the fields, rules and expected messages.
2. Build a data table: case ID, input values, technique (positive/negative/boundary/edge), expected result.
3. Execute each row in the browser. Capture the visible result, the network status of the save call, and the console.
4. For write operations: refresh and re-open to verify persistence; check dependent pages.
5. Execute search/filter/sort/pagination cases against known data.
6. Compare actual vs expected; record Pass/Fail/Blocked/Not Executed.
7. Evidence for every failure; update Excel; write the report.

## 6. Testing Checklist
- [ ] Create / Read / Update / Delete each verified, including after refresh (Delete only when authorised, `test-data-retention §7`)
- [ ] Required-field validation
- [ ] Format/type validation (email, phone, number, date, file type/size)
- [ ] Boundary values on every ranged field
- [ ] Negative and edge-case inputs
- [ ] Duplicate-entry handling
- [ ] Search (exact, partial, no-result, special characters)
- [ ] Filters (single, combined, reset)
- [ ] Sorting (asc/desc, ties, nulls, numeric vs text)
- [ ] Pagination (first/last/next/prev, page size, totals)
- [ ] Success and error messages: text, placement, clearing
- [ ] Scenario-level edge cases (double submit, cancel/back/refresh mid-flow, network loss, invalid state transitions) handed to qa-edge-case-discovery

## 7. Expected Results
- Valid input is accepted and saved with a success message; invalid input is rejected with a specific, correctly placed error and nothing is saved.
- Boundaries behave exactly as specified (inclusive/exclusive).
- Data persists after refresh and re-login; deleted data disappears everywhere.
- Search/filter/sort/pagination results are complete and correctly ordered.

## 8. Pass/Fail Criteria
- **Pass**: the observed behaviour equals the expected result for every data row of the case.
- **Fail**: any row deviates (wrong acceptance/rejection, missing/incorrect message, data not persisted, wrong result set). Actual result + evidence required.
- **Blocked**: missing data, permission, environment, or write authorisation (reason required).
- **Not Executed**: out of scope for this run (reason required).

## 9. Required Inputs and Outputs
**Inputs**: base URL; role/credentials; feature or test-case IDs in scope; requirements/acceptance criteria (optional); Excel path; write authorisation flag.

**Outputs**:
- `artifacts/reports/functional-<module>-<YYYYMMDD>.md`: | TC ID | Data row | Technique | Input | Expected | Actual | Status | Bug ID | Screenshot |
- Excel rows updated (status, actual result, Bug ID, exact screenshot filenames)
- Evidence files per **qa-screenshot-annotation**
