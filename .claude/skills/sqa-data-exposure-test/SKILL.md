---
name: sqa-data-exposure-test
description: Use when personal, financial, health or secret data could reach someone or some place it should not - in API responses, page source, URLs, browser storage, console, logs, caches, error messages, exports, emails or screenshots of admin tools - or when asked whether the application leaks data.
---

# Skill: Sensitive Data Exposure

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category passive` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Follows each kind of sensitive data through the application and shows where it appears without need.
- **In scope:** responses, page source, addresses, storage in the browser, console, client logs, caches, error pages, exports, emails; and, with read-only access, how storage holds it. OWASP A04:2025, A01:2025, API3:2023.
- **Not in scope (owner):** who may open a record → sqa-permission-test. Fields the API accepts → sqa-api-security-test. Secrets in the source → sqa-secret-scan.

## 2. When to activate
- The application handles personal, payment, health or identity data, or documents.
- New endpoints, exports, emails, analytics or support tools.

## 3. Required inputs
- The data classes of the project: what is secret, what is personal, and which role needs what.
- Recorded responses of the normal flows (sqa-api-test).
- One test account per role, with recognisable test values.

**Preconditions:**
- The test accounts hold made-up data, so that a leak can be shown without real data.
- When real data is visible anyway, stop and report (`sqa-security-scope §2`).

## 4. Workflow
1. **Classify.** List each sensitive field, its class, and the roles that need it.
2. **Plant.** Give a test account unique made-up values, such as the phone number `+0000007731`.
3. **Walk the normal flows** of each role and search for the values in: API responses, page source, address bar and referrer, local and session storage, cookies, console.
4. **Compare need and delivery.** The response holds only what the screen needs. A value hidden by the page but present in the response counts.
5. **Errors.** Look at the messages of ordinary errors for queries, paths, internal names and other people's data.
6. **Leaving the page.** Exports, print views, emails, notifications and links: who gets them, and does the link work without signing in?
7. **After logout:** the back button and the cache show no private page.
8. **Storage,** only through sqa-database-tester with read-only access: passwords are hashed with a modern method, and fields the project calls secret are encrypted. Look at the form of the value, not at real contents.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | The owner opens the profile | Their own data, complete |
| Negative | A lower role opens the same list | Without the fields it does not need |
| Negative | Search for the planted value in addresses, storage and console | Not found |
| Negative | Wrong sign-in, missing record, server error | No internals and no personal data |
| Boundary / edge | Very long list or export | No hidden extra columns |
| Boundary / edge | Partly hidden value such as the last four digits | The response does not hold the full value |
| Boundary / edge | Shared or copied link, opened when logged out | No access |
| Boundary / edge | Deleted or deactivated user | Not in lists, search or autocomplete for other roles |

## 5. Validation rules
- The source of the expected result is the role matrix or the data classes. Without them, ask.
- An ID or a first name is not always sensitive. Use the project's classes.
- A field is exposed when it reaches the client, whether shown or not.

**Failure classification:** a role receives a sensitive field it does not need: **Confirmed Vulnerability**. Sensitive data in an address or in storage without a shown reader: **Potential Vulnerability**. Internal names in an error: **Security Observation**.

## 6. Dependencies
sqa-api-test (recorded responses), sqa-permission-test (role matrix), sqa-security-config-test (cache headers), sqa-notification-test (emails), sqa-risk-score, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/data-exposure-<YYYYMMDD>.md`:
```
| Data class | Field | Role | Place (response, address, storage, log, export, mail) | Needed? | Found | Class | Bug ID | Evidence |
```
**Evidence:** the response with the planted values of the test account, as recorded. Real data is described by field and count only (`sqa-security-scope §6`).
**Reporting:** name field, place and role. One missing filter on many endpoints is one finding.

## 8. Limitations and safety
- Only the test accounts' own data is collected. No lists are downloaded to look for leaks.
- Never open a screen with real people's data in order to take a screenshot.
- This is no statement about data protection law.

## 9. Example
The public product list shows a vendor's name. Its response also holds `vendor.email` and `vendor.phone` with the planted values.
- **Expected:** name only.
- **Class:** Confirmed Vulnerability, API3:2023.
- **Evidence:** the response excerpt with the planted phone number.

## 10. Quality criteria
- Every sensitive class was followed in every place listed in step 3.
- Findings are shown with planted data, never with real data.
- The report lists the places that were not checked, such as server logs without access.
