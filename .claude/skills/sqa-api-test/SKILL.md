---
name: sqa-api-test
description: Use when testing a REST or GraphQL API or the API behind a UI - endpoint inventory from real traffic, status codes, response schema and data types, validation errors, error handling, and how the UI handles failed requests. Use for API and integration testing. Access control → sqa-permission-test; UI vs API values → sqa-data-integrity-test; response times and duplicate calls → sqa-performance-test.
---

# Skill: API & Integration Testing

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
`sqa-api-test` — API & Integration Testing

## 2. Description
Captures the real API traffic produced by UI actions, replays and mutates those calls directly (valid, invalid, unauthenticated, wrong role), and compares API data with what the UI renders.

## 3. Objective
Detect wrong status codes, schema/data errors, auth/authorization holes, poor error handling, UI/API data mismatches, and wasteful or duplicate requests.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (sqa-evidence-integrity §1) **automatically**: duplicate check in **sqa-issue-tracking** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **sqa-screenshot**, named per **sqa-evidence-naming**, uploaded and linked via **sqa-drive-upload**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **sqa-hero**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, sqa-drive-upload) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Discover endpoints** by recording network traffic while performing each UI action (method, URL, request body, status, response, timing). Add OpenAPI/Swagger, Postman collections or route files if available.
- For each endpoint:
  - **Happy path**: expected status (200/201/204), content type, response schema (required fields, types, formats), correct data.
  - **Validation**: missing/invalid fields → 400/422 with a readable message and no partial write.
  - **Access control** (no/expired/malformed token → 401, wrong role → 403, IDOR): owned by **sqa-permission-test**, which reuses this endpoint inventory.
  - **Error handling**: non-existent ID → 404. Server error and timeout are simulated by intercepting the UI request. The UI must show an error state and stay usable; no white screen.
  - **Duplicate writes**: a double POST must not create two records (scenario owned by sqa-edge-case-test; duplicate GETs and timings by sqa-performance-test).
  - **Consistency**: list counts equal totals and pagination metadata is correct. Whether UI values equal API values is judged by **sqa-data-integrity-test** using the responses captured here.
  - **Timings**: record each call's duration in the output; slowness and payload size are judged by **sqa-performance-test**.
- **Neighbours:** breaking changes between versions, consumers and webhooks → sqa-contract-test. Live messages → sqa-websocket-test. Protected fields, excess data, closed methods and limits → sqa-api-security-test, which reuses this inventory.
- **GraphQL** (when the API is GraphQL): errors usually arrive as HTTP 200 with an `errors` array, so judge `data` and `errors`, not only the status code. Test required arguments and types, unknown fields, nulls in nested objects and cursor pagination, and record whether introspection and query depth/complexity limits follow the project's policy (observe only; no heavy queries).
- Use the tokens obtained by real login for each role. In reports and excerpts, name tokens and other secrets by their registry variable (`sqa-test-data-preservation §6`); every other value stays as recorded, not masked (sqa-evidence-integrity §4).
- Register every resource a request creates, and keep it. Call DELETE endpoints only with the deletion authorisation, on a resource created for that check (`sqa-test-data-preservation §7`).
- Use only test data. No write calls against production without authorisation.
- Evidence via **sqa-screenshot**: screenshot the UI state related to the call. Where there is no UI, render the relevant request/response on a page with its values as recorded, capture it and annotate it (sqa-evidence-integrity §5: no asterisks or masking). Also attach the HAR or network-log excerpt path in the Actual Result. Issue types: `StatusCode`, `Schema`, `Validation`, `ErrorHandling`, `PaginationMeta`.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, sqa-drive-upload).

## 5. Execution Steps
1. Log in per role; record network traffic while running the key UI flows; build the endpoint inventory.
2. For each endpoint, run the happy, validation, not-found and error cases using direct requests (access-control cases: sqa-permission-test).
3. Run the interception cases (500, timeout, offline) through the UI and observe the error states.
4. Hand the captured responses to sqa-data-integrity-test (UI = API) and the timings to sqa-performance-test.
5. Evidence → Excel → report.

## 6. Testing Checklist
- [ ] Endpoint inventory built from real traffic
- [ ] Status codes correct for success and error cases
- [ ] Response schema and data types correct
- [ ] Endpoint inventory handed to sqa-permission-test, captured responses to sqa-data-integrity-test, timings to sqa-performance-test
- [ ] 400/422 with clear messages; no partial writes
- [ ] 404 for missing resources
- [ ] UI handles 5xx/timeouts/offline gracefully
- [ ] Nothing masked in any text output, report or screenshot

## 7. Expected Results
Every endpoint returns correct status codes and schema-valid data, returns clear errors, and the UI handles failures gracefully.

## 8. Pass/Fail Criteria
- **Pass**: all cases for the endpoint behave as expected.
- **Fail**: any deviation, with the actual result (method, URL, status, response excerpt) + evidence.
- **Blocked**: an endpoint requires an unavailable role/data/service (reason required).

## 9. Required Inputs and Outputs
**Inputs**: base URL / API base URL; credentials per role; API spec (optional); flows to record; write authorisation; Excel path.

**Outputs**:
- `artifacts/reports/api-<YYYYMMDD>.md`: | TC ID | Method | Endpoint | Role | Case | Expected | Actual | Time ms | Status | Bug ID | Screenshot |
- `artifacts/reports/network-<TC_ID>.json` (as recorded) for failures
- Excel rows updated; evidence per **sqa-screenshot**
