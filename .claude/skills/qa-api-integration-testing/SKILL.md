---
name: qa-api-integration-testing
description: Validate API requests/responses behind the UI - status codes, response schema and data, frontend/backend data consistency, authentication and role authorization, error handling, failed/slow requests, and duplicate or unnecessary calls. Use for API testing, integration testing, and auth/permission checks.
---

# Skill: API & Integration Testing

## 1. Skill Name
`qa-api-integration-testing` — API & Integration Testing

## 2. Description
Captures the real API traffic produced by UI actions, replays and mutates those calls directly (valid, invalid, unauthenticated, wrong role), and compares API data with what the UI renders.

## 3. Objective
Detect wrong status codes, schema/data errors, auth/authorization holes, poor error handling, UI/API data mismatches, and wasteful or duplicate requests.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every issue has evidence: actual + annotated screenshot via **qa-screenshot-annotation**, named per **qa-evidence-naming**, after a duplicate check in **qa-issue-management**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite), and write the exact filename(s) into Excel. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Discover endpoints** by recording network traffic while performing each UI action (method, URL, request body, status, response, timing). Add OpenAPI/Swagger, Postman collections or route files if available.
- For each endpoint:
  - **Happy path**: expected status (200/201/204), content type, response schema (required fields, types, formats), correct data.
  - **Validation**: missing/invalid fields → 400/422 with a readable message and no partial write.
  - **AuthN**: no token, expired token, malformed token → 401.
  - **AuthZ**: each role on each endpoint. Wrong role → 403. Accessing another tenant's/vendor's IDs (IDOR) → 403/404.
  - **Error handling**: non-existent ID → 404. Server error and timeout are simulated by intercepting the UI request. The UI must show an error state and stay usable; no white screen.
  - **Idempotency/duplicates**: double POST via double-click; identical GETs fired within ~1 s on page load.
  - **Consistency**: values rendered in the UI equal the response values (after formatting); list counts equal totals; pagination metadata is correct.
  - **Performance**: flag responses slower than the threshold (default 2 s) and oversized payloads.
- Use the tokens obtained by real login for each role. Never print secrets or tokens into reports; mask them (`Bearer ****abcd`).
- Use only test data. No write calls against production without authorisation.
- Evidence via **qa-screenshot-annotation**: screenshot the UI state related to the call. Where there is no UI, render the request/response (masked) on a page and annotate it. Also attach the HAR or network-log excerpt path in the Actual Result. Issue types: `StatusCode`, `Schema`, `AuthN`, `AuthZ`, `ErrorHandling`, `ApiUiMismatch`, `DuplicateRequest`, `Slow`.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference.

## 5. Execution Steps
1. Log in per role; record network traffic while running the key UI flows; build the endpoint inventory.
2. For each endpoint, run the happy, validation, authN, authZ, not-found and error cases using direct requests.
3. Run the interception cases (500, timeout, offline) through the UI and observe the error states.
4. Compare the UI with the API data for each rendered list/detail.
5. Analyse the traffic for duplicates and slow calls.
6. Evidence → Excel → report.

## 6. Testing Checklist
- [ ] Endpoint inventory built from real traffic
- [ ] Status codes correct for success and error cases
- [ ] Response schema and data types correct
- [ ] UI data = API data
- [ ] 401 without/with invalid token
- [ ] 403 for wrong role; no IDOR
- [ ] 400/422 with clear messages; no partial writes
- [ ] 404 for missing resources
- [ ] UI handles 5xx/timeouts/offline gracefully
- [ ] No duplicate or unnecessary requests
- [ ] Response times within threshold
- [ ] Secrets masked in all outputs

## 7. Expected Results
Every endpoint returns correct status codes and schema-valid data, enforces authentication and authorisation, returns clear errors, matches what the UI shows, and is called only as often as needed.

## 8. Pass/Fail Criteria
- **Pass**: all cases for the endpoint behave as expected.
- **Fail**: any deviation, with the actual result (method, URL, status, masked response excerpt) + evidence.
- **Blocked**: an endpoint requires an unavailable role/data/service (reason required).

## 9. Required Inputs and Outputs
**Inputs**: base URL / API base URL; credentials per role; API spec (optional); flows to record; performance threshold; write authorisation; Excel path.

**Outputs**:
- `artifacts/reports/api-<YYYYMMDD>.md`: | TC ID | Method | Endpoint | Role | Case | Expected | Actual | Time ms | Status | Bug ID | Screenshot |
- `artifacts/reports/network-<TC_ID>.json` (masked) for failures
- Excel rows updated; evidence per **qa-screenshot-annotation**
