---
name: qa-react-admin-vendor-sync
description: Test React state updates and Admin-to-Vendor data synchronization - change data as Admin, verify it in Vendor panels (live, after refresh, after re-login), detect stale state, caching problems, race conditions, duplicate requests, API-vs-UI mismatches and role-permission leaks. Use for multi-role dashboards and admin/vendor/customer panels.
---

# Skill: React & Admin-Vendor Synchronization Testing

## 1. Skill Name
`qa-react-admin-vendor-sync` — React & Admin-Vendor Synchronization Testing

## 2. Description
Runs two (or more) isolated browser sessions side by side, one per role (e.g. Admin and Vendor). Changes data in one session and observes the other through the UI, the network traffic and the API, to verify that React components re-render with correct, fresh data and that role permissions hold.

## 3. Objective
Detect stale UI state, cache invalidation bugs, missing re-renders, optimistic updates that never reconcile, race conditions, duplicate or unnecessary requests, frontend/backend inconsistencies, and permission leaks between roles.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every issue has evidence: actual + annotated screenshot via **qa-screenshot-annotation**, named per **qa-evidence-naming**, after a duplicate check in **qa-issue-management**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite), and write the exact filename(s) into Excel. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- Use **separate browser contexts** per role (separate storage/cookies). Never share a session.
- Learn the intended sync model first: real-time (WebSocket/SSE/polling), on focus/navigation, or only on refresh. Write it down as the expected behaviour. If it is unknown, test all three moments and report the observed model.
- For each synchronised entity (product, price, stock, order status, commission, settings, permissions, user status):
  1. Record the baseline in both roles (UI value + API response).
  2. Change it as Admin and verify the Admin UI immediately (no full reload needed, success message, value re-rendered everywhere on the Admin page).
  3. In Vendor: observe without reload for up to the agreed sync window (default 5 s) → then navigate within the app (SPA route change) → then hard refresh → then log out and log in. Record the value at each moment.
  4. Compare the Vendor UI with the Vendor-scoped API response for the same entity.
- Permission tests: the Vendor must not see Admin-only fields/actions/data of other vendors. Call the Admin endpoints with the Vendor token directly and expect 401/403. Hidden in the UI is not the same as protected in the API.
- React-specific probes:
  - Watch for full page reloads (`framenavigated`) where SPA updates are expected.
  - Count identical requests fired within about 1 s (duplicate fetch / StrictMode / effect loops).
  - Rapid double-edit (race): the last write should win, and the UI must not show the older value.
  - Optimistic update followed by a server error: the UI must roll back.
  - Back/forward navigation shows current data, not a cached snapshot.
  - Console warnings such as "Cannot update a component while rendering" or key warnings.
- Restore any data you changed (or use self-created records). No production changes without authorisation.
- Evidence via **qa-screenshot-annotation** for every defect. Capture **both** roles' screens: the Admin with the new value and the Vendor with the stale value, as two screenshots both listed in Excel. Issue types: `StaleState`, `SyncDelay`, `PermissionLeak`, `DuplicateRequest`, `RaceCondition`, `ApiUiMismatch`.

## 5. Execution Steps
1. Open an Admin context and a Vendor context; log in both; attach a network logger to each.
2. List the entities to verify and their expected sync model.
3. For each entity: baseline → Admin change → observe Vendor (live / navigate / refresh / re-login) → compare with the API.
4. Run the permission probes (UI visibility plus direct API calls with the Vendor token).
5. Run the race, rollback and duplicate-request probes.
6. Restore data; capture evidence; update Excel; write the report.

## 6. Testing Checklist
- [ ] Separate contexts per role
- [ ] Admin UI updates immediately after its own change
- [ ] Vendor reflects the change within the expected window without reload (if real-time is expected)
- [ ] Vendor correct after in-app navigation, hard refresh, logout/login
- [ ] Vendor UI = Vendor API response
- [ ] Inactive/deleted/Admin-only data hidden from the Vendor (UI **and** API)
- [ ] Vendor cannot call Admin endpoints (401/403)
- [ ] No duplicate/unnecessary requests
- [ ] No unexpected full page reload
- [ ] Race conditions: the last write wins
- [ ] Failed optimistic updates roll back
- [ ] No React console errors/warnings
- [ ] Data restored after the test

## 7. Expected Results
Changes made by Admin are reflected in the Vendor view exactly as the sync model specifies, remain consistent after refresh and re-login, and match the API. Role boundaries are enforced in both the UI and the API, and there are no redundant network calls.

## 8. Pass/Fail Criteria
- **Pass**: every checkpoint shows the expected value and the expected permission behaviour.
- **Fail**: a stale value after the sync window, after refresh, or after re-login; a UI/API mismatch; a permission leak; a duplicate request; a race inconsistency. Actual values with timestamps + evidence from both roles required.
- **Blocked**: a second role account, write permission, or the environment is unavailable (reason required).

## 9. Required Inputs and Outputs
**Inputs**: base URL; credentials for Admin and Vendor (and other roles); entities to verify; expected sync model and window; API base path (optional); write authorisation.

**Outputs**:
- `artifacts/reports/sync-<YYYYMMDD>.md`: | TC ID | Entity | Change | Admin UI | Vendor live (t) | After nav | After refresh | After re-login | Vendor API | Status | Bug ID | Screenshots |
- Network log excerpt per failing case
- Excel rows updated; evidence per **qa-screenshot-annotation**
