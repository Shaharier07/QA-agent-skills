---
name: sqa-permission-test
description: Use when testing login, logout, sessions, user roles or permissions - who can see or do what, restricted pages and actions, direct URL or API access by the wrong role or when logged out, access to another user's or tenant's records (IDOR, BOLA), functions of a higher role (BFLA), rules that depend on owner, branch, amount or status (ABAC), session expiry, privilege escalation, and access after a role or permission change.
---

# Skill: Authentication, Roles & Permissions

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Validates authentication, authorization and role-based access control, in the UI **and** on the server.
- **In scope:** login and logout; session lifetime and invalidation; role → page / action / data-scope / endpoint access (RBAC); access that depends on attributes (ABAC); ownership isolation; privilege escalation through the application's own requests; access after role or permission changes.
- **Baseline and depth:** steps 7 and 8 are the baseline for every login. Password policy, reset, MFA and lockout in depth → sqa-login-security-test. Tokens, refresh, fixation and concurrent sessions in depth → sqa-session-security-test. Isolation of customers on every path → sqa-tenant-isolation-test. Those skills cite the baseline and do not repeat it.
- **Not in scope (owner):** API contract and error formats → sqa-api-test. Correctness of the data a role sees → sqa-data-integrity-test. Penetration testing, vulnerability scanning and brute force are out of scope unless the user explicitly authorises them as a separate engagement.

## 2. When to activate
- Any application with more than one role, panel or tenant; any login.
- "User can see X they shouldn't", "permission not applied", "still logged in after logout".
- After changes to roles, permissions, menus or authentication; within full application testing and regression.

## 3. Required inputs
- Role list with **authorised test accounts**. Where ownership matters, use two accounts of the same role (e.g. two vendors) to test isolation.
- The permission rules: documentation, the app's role/permission settings screen, or the user's confirmation. Cells that nobody can confirm are asked about, never guessed.
- Environment and authorisation to test access control there. Session expiry settings, if known. API base path (optional).

## 4. Workflow
1. **Roles.** List the roles from the inputs and the app's role settings. Never create roles or accounts on production without authorisation.
2. **Discover per role** the pages, menu items, actions and endpoints. Reuse sqa-page-coverage ledgers and the sqa-api-test endpoint inventory when they exist.
3. **Expected matrix.** Role × resource (page, action, data scope, endpoint) → `Allow` / `Deny` / `Own only` / `If <condition>`. Note the source of every cell.
   - **Attribute rules (ABAC):** where access depends on owner, branch, department, amount, status or time, write one row per condition, and test a case that just meets it and one that just misses it.
4. **UI visibility.** Each role sees exactly its allowed menus, buttons, fields and records.
5. **Direct access.**
   - Open every denied page's URL directly, as the denied role and when logged out. Expect a redirect to login or an access-denied page, with no flash of data.
   - Replay every denied action's request with that role's session. Expect 401/403. Hidden in the UI is not the same as protected on the server.
6. **Object level (IDOR / BOLA, API1:2023).** As user A, request user or tenant B's record IDs (view, edit, delete, export, download). Expect 403/404 and no data in the response.
7. **Authentication.** No token, expired token, malformed or tampered token → 401. A wrong password gives a generic error that does not reveal whether the account exists. Lockout or rate limiting behaves as documented. Observe it; do not brute force.
8. **Session.**
   - After logout, the back button and reused old cookies/tokens give no access.
   - The session expires after the documented idle time (use a shortened test setting where available).
   - Behaviour with several tabs and concurrent logins matches the rules.
9. **Privilege escalation.** Adding protected fields to your own requests (e.g. `role`, `is_admin`, `tenant_id`, `price` in a profile or order update) is rejected or ignored. A low role cannot reach higher-role functions by changing paths, methods or IDs (BFLA, API5:2023). Check both directions: *vertical* (a higher role's function) and *horizontal* (another user of the same role).
10. **Permission change.** An admin grants or revokes a permission, or changes a user's role. The affected session reflects it as the rules say (immediately, at the next request, or at next login). Cached menus must not keep the old access.
11. **Restore** every role and permission you changed. After a failure, capture the failing state first. Test accounts stay (`sqa-test-data-preservation §8`).

## 5. Validation rules
- A Deny must be enforced server-side. A 200 with an empty page can still leak data; read the response body.
- Error and redirect pages must not reveal protected data.
- Judge against the expected matrix only. An unconfirmed cell gives **Observation**, not Fail.
- Re-test every leak with a fresh session before reporting it.

## 6. Dependencies
sqa-threat-model (scope gate: `access-control`, `authentication`, `session`), sqa-risk-score (class and score of a leak), sqa-page-coverage (pages and actions per role), sqa-api-test (endpoint inventory, request replay), sqa-data-integrity-test (data shown to each role), sqa-screenshot (evidence; nothing is masked in an image, sqa-evidence-integrity §5), sqa-issue-tracking (duplicate check).

## 7. Output format
`artifacts/reports/auth-permission-<YYYYMMDD>.md`:
```
| Role | Resource (page / action / endpoint / data scope) | Expected | UI result | Direct URL / API result | Status | Bug ID | Evidence |
```
Plus the session results (logout, expiry, multiple tabs), the permission-change results, and the list of restored settings.
Issue types: `AuthN`, `AuthZ`, `IDOR`, `PermissionLeak`, `PrivilegeEscalation`, `SessionNotInvalidated`, `SessionExpiry`, `AccountEnumeration`.

## 8. Limitations and safety
- Use only authorised test accounts and environments.
- Nothing is masked in the evidence (sqa-evidence-integrity §4, §5). In text, tokens, cookies and passwords are named by their registry variable (`sqa-test-data-preservation §6`).
- No brute force, denial of service or exploitation beyond confirming that access is possible.
- If a probe exposes **real** user data: stop that probe, download nothing, and report it to the user immediately.

## 9. Example
Rule: vendors manage only their own products.
- **UI:** Vendor A sees only their own products. The "Delete" button is hidden for products of other vendors.
- **Direct request:** Vendor A sends `DELETE /products/{id of Vendor B's product}`.
  - Expected: 403.
  - Actual: 200, and the product disappears for Vendor B.
- **Verdict:** `IDOR`, Critical.
- **Evidence:** the request/response as text, as recorded, plus a combined screenshot of Vendor B's list before and after.

## 10. Quality criteria
- Every role × resource cell has a result, or a reason it was not tested.
- Every denied resource was also tried directly (URL or request), not only checked for UI visibility.
- Isolation was tested with two accounts wherever ownership matters.
- Every changed role or permission was restored.
