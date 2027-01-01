---
name: sqa-data-integrity-test
description: Use when data must be proven correct and consistent everywhere it appears - after create/update/delete, across user panels or roles (e.g. admin to vendor to customer), between UI, API, exports and reports, after refresh or re-login, across related records, and under concurrent edits. Also for stale state, sync delays, missing or duplicated records, and statuses that do not propagate. Works with any frontend framework, backend or client.
---

# Skill: Data Integrity & Synchronization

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
Proves that stored data is correct and consistent everywhere it is shown or used.
- **In scope:** what a create/update/delete really stored; synchronization between panels, roles and clients (web, mobile, email/notifications); UI ↔ API ↔ export/report consistency; relationships (parent/child, totals vs line items, counters, aggregates); persistence after refresh and re-login; status propagation; missing or duplicated records; lists, pagination and filters matching the underlying data; concurrent updates; stale client state.
- **Not in scope (owner):** whether a feature behaves per its requirements → sqa-functional-test. Computing the expected numbers → sqa-calculation-test (used here as the oracle). API contract (status codes, schema, errors) → sqa-api-test. Who may see or do what → sqa-permission-test. Request counts and timings → sqa-performance-test. Before and after a migration or import → sqa-data-migration-test. The live channel itself → sqa-websocket-test. Content of messages and files → sqa-notification-test, sqa-file-test.

sqa-functional-test proves a feature works on its own page; this skill proves the data it produced is right everywhere else.

## 2. When to activate
- After a write whose data is shown in another panel, role, report, export or client.
- Reports such as "admin change not showing for the vendor", "stale data", "count doesn't match", "duplicate order", "status not updated".
- Multi-role, multi-panel or multi-tenant applications; dashboards with aggregates.
- Within full application testing and regression, for modules that share data.

## 3. Required inputs
- Environment and write authorisation. Without it, write cases are **Blocked** (reason: no write authorisation).
- One account per role or panel involved. Never share one session between roles.
- The entities in scope and every place each one appears (pages, roles, endpoints, exports, reports, notifications).
- The intended sync model per entity, if known: real-time (WebSocket/SSE/polling), on navigation or focus, on refresh only, or scheduled/batch with a documented delay.
- Business rules or expected values (or derive them with sqa-calculation-test); API docs (optional).

## 4. Workflow
1. **Map the data.** For each entity, list every place it appears and its relationships (e.g. order → line items → totals → payout → reports). Write down the sync model; if it is unknown, check every checkpoint below and report the model you observed.
2. **Baseline.** Record the value in every place (UI value and API response) before changing anything.
3. **Change it once** through the normal UI, as the role that owns it, on a self-created test record. The acting view must update at once and everywhere on that page. A success message is not proof.
4. **Checkpoints** in every other place, each recorded with value and timestamp: without reload for the sync window (default 5 s when real-time is expected) → in-app navigation → hard refresh → logout and login → after the documented interval for scheduled sync.
5. **Compare** each UI value with the API response that the same role receives (after formatting); exports and reports with the source records; totals and counters with their line items, using sqa-calculation-test as the oracle.
6. **Record sets.** Each record appears exactly once. Compare list counts with totals and pagination metadata; page through to find repeats or gaps between pages; apply filters and check the result is exactly the matching subset.
7. **Relationships and status.** Deleting or deactivating a parent (only when authorised, `sqa-test-data-preservation §7`) updates or blocks its children as the rules say. A status change (e.g. pending → approved → shipped) appears identically for every role, list, filter and report.
8. **Concurrency** (where the business allows simultaneous edits): two sessions edit the same record → the documented rule (last write wins, conflict warning or lock) holds, and no session keeps showing the older value as current. Rapid double edits must not leave the UI on the older value.
9. **Client state** (any SPA or mobile framework):
   - no full page reload where in-app updates are expected;
   - an optimistic update followed by a server error rolls back;
   - back/forward shows current data, not a cached snapshot;
   - the console has no framework state errors (e.g. React "Cannot update a component while rendering", Vue reactivity warnings, Angular change-detection errors).
10. **Keep** the self-created records, registered (`sqa-test-data-preservation §3`). Restore changed shared settings, and leave a record that failed as it is (`sqa-test-data-preservation §8`). List both.

## 5. Validation rules
- A toast, a 200 response or a closed modal is not proof of saved data. Re-read the data from another place (refresh, another role, the API).
- Compare like with like: same record ID, currency, rounding, time zone and filter.
- A difference is a defect only after ruling out the documented sync delay, cache lifetime and changes by other testers. If any of these is unclear, record an **Observation** and pass it to sqa-root-cause.
- Re-check every mismatch once before reporting it.

## 6. Dependencies
sqa-calculation-test (expected values), sqa-api-test (endpoint inventory, captured responses), sqa-permission-test (role accounts and what each role may see), sqa-screenshot (evidence of both sides of a mismatch, usually as a combined image), sqa-issue-tracking (duplicate check), sqa-cpu-guard (several sessions at once).

## 7. Output format
`artifacts/reports/data-integrity-<YYYYMMDD>.md`:
```
| TC ID | Entity / record | Change | Place checked (role · page/API/export) | Live (t) | After nav | After refresh | After re-login | API value | Expected | Status | Bug ID | Evidence |
```
Plus the observed sync model per entity, the record-set checks (count, duplicates, gaps), and the list of restored settings and preserved data.
Issue types: `StaleState`, `SyncDelay`, `ApiUiMismatch`, `NotPersisted`, `MissingRecord`, `DuplicateRecord`, `RelationBroken`, `StatusNotPropagated`, `RaceCondition`, `NoRollback`.

## 8. Limitations and safety
- Write only on authorised environments and only to self-created records, which are registered and never removed afterwards.
- Use a separate browser context or session per role.
- Read the database only if the user provides read-only test access; never write to it directly.
- A missing role account makes the case **Blocked**. Never simulate a role by editing tokens or local storage.

## 9. Example
Entity: product price. Places: admin edit page, vendor product list, customer product page, the vendor's product endpoint, CSV export.
1. Baseline: 100.00 everywhere.
2. Admin sets 120.00, and the admin page shows 120.00.
3. Vendor list: 100.00 after 5 s, 120.00 after refresh. This passes if the documented model is "on refresh".
4. Customer page, API and export all show 120.00.
5. Mark the product as passed in the registry. It stays, at 120.00.

A failing case: the vendor sees 100.00 after re-login while the API returns 120.00. That is an `ApiUiMismatch`. Its evidence is a combined screenshot (admin 120.00 | vendor 100.00) plus the network excerpt.

## 10. Quality criteria
- Every in-scope entity has a checkpoint row for every place it appears, or a reason it was not checked.
- Every mismatch states expected vs actual with timestamps, has evidence from both sides, and was re-checked once.
- Record-set checks were done for every list in scope.
- Changed shared settings were restored, and every self-created record is registered and kept.
