---
name: sqa-tenant-isolation-test
description: Use when one application serves several customers, companies, shops, branches or workspaces and their data must stay apart - reading or changing another tenant's records, leaks through search, exports, reports, files, caches or notifications, users who belong to several tenants, tenant switching, or tenant settings that affect others.
---

# Skill: Multi-Tenant Isolation

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category access-control` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Proves that no tenant can see, change or influence another tenant's data, by any path.
- **In scope:** isolation in pages, endpoints, lists, search, counts, exports, files, caches, jobs, notifications and settings; users with several tenants; tenant switching. OWASP A01:2025, API1:2023.
- **Not in scope (owner):** roles inside one tenant → sqa-permission-test. Correct sync inside one tenant → sqa-data-integrity-test. Direct reading of storage → sqa-database-tester.

## 2. When to activate
- SaaS, marketplaces, franchises, branch or agency systems, or any record with an owner organisation.
- A change to queries, caching, exports, search or the tenant switch.

## 3. Required inputs
- Two test tenants, A and B, each with an admin and a normal user; one user who belongs to both, when that exists.
- The list of entities that belong to a tenant, and of those that are shared on purpose.
- How the tenant is chosen: subdomain, path, header, token claim or session.

**Preconditions:**
- Both tenants belong to the test. Another customer's tenant is never used.
- Each tenant has registered records with a clear mark, such as a name that starts with `QA-A` or `QA-B`.

## 4. Workflow
1. **Ownership map.** For each entity: owner tenant, places where it appears, shared or private.
2. **Seed.** Create one marked record per entity in A and in B, and register it.
3. **Direct access.** As A, request B's record by its ID: read, update, delete function (only when authorised), export, download, print.
4. **Tenant selector.** As A, change the tenant in the header, path, query, body or subdomain to B.
5. **Lists and totals.** Search for B's mark as A. Compare counts, filters, autocomplete, dashboards and reports with what A owns.
6. **Files and links.** Open a file address of B as A, and when logged out.
7. **Indirect paths.** Emails, notifications, webhooks, audit logs, imports, scheduled reports and support views.
8. **Cache.** Open the same page as A, then as B, in both orders. The second user never sees the first user's data.
9. **Switching.** The user with both tenants switches. Open tabs, drafts and filters do not mix.
10. **Settings.** A change of A's settings, limits or branding does not change B.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | A reads its own record everywhere it should appear | Shown with correct totals |
| Positive | An entity that is shared on purpose | Visible to both, editable only by its owner |
| Negative | A requests B's record ID | 403 or 404, with no data in the body |
| Negative | A's token with B's tenant header | Refused; nothing is written |
| Negative | B's file address opened as A or logged out | Refused |
| Boundary / edge | A record moved from A to B | A loses access at once, also in exports and search |
| Boundary / edge | User removed from B while signed in there | Access ends as documented |
| Boundary / edge | The same number or slug exists in A and B | Each tenant sees only its own |
| Boundary / edge | A tenant with no records | Empty lists, not another tenant's data |

## 5. Validation rules
- A record that A can list but not open is still a leak.
- A different status for "exists in B" and "does not exist" reveals information. Record it.
- Prove a leak with the marked record of your own tenant B, never with real data.

**Failure classification:** any data or effect that crosses tenants is a **Confirmed Vulnerability**, as a rule Critical or High. A guessable ID that is refused correctly is a **Security Observation**. Another customer's data on the screen: stop at once (`sqa-security-scope §2`).

## 6. Dependencies
sqa-threat-model (scope gate), sqa-permission-test (roles, object access), sqa-data-integrity-test (where each entity appears), sqa-notification-test and sqa-file-test (indirect paths), sqa-risk-score, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/tenant-isolation-<YYYYMMDD>.md`:
```
| Entity | Path (page, API, export, file, mail, cache) | Actor | Target tenant | Expected | Actual | Class | Bug ID | Evidence |
Paths not tested: … (reason)
```
**Evidence:** request and response as text, and a combined image of B's record and what A sees.
**Reporting:** name the entity and the path. "Isolation works" is only said for the entities and paths in the table.

## 8. Limitations and safety
- Without two tenants the whole skill is Blocked.
- Changes and deletions are tried only on your own marked records.
- Isolation in storage, backups and logs needs read-only access and is otherwise not covered.

## 9. Example
As a user of tenant A, `GET /api/reports/sales?tenant=B` returns 200 with one row, `QA-B-ORDER-01`.
- **Expected:** 403, or A's own report.
- **Control case:** the same request without the parameter returns only A's rows.
- **Class:** Confirmed Vulnerability, API1:2023.

## 10. Quality criteria
- Every private entity was tested on every path where it appears, or the gap is listed.
- Both directions were tested: A to B and B to A.
- Lists, totals, files and caches were covered, not only record pages.
