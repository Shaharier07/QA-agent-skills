---
name: sqa-api-security-test
description: Use when an API needs a security assessment or a coverage map against the OWASP API Security Top 10 - protected fields accepted in a request (mass assignment), responses with more data than needed, HTTP methods that should be refused, rate limit configuration, undocumented or old API versions, and trust in partner APIs - on an authorised environment.
---

# Skill: OWASP API Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category api` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows whether the API protects itself when nobody uses the screens it was made for.
- **In scope:** the coverage map; protected and unknown fields; excess data; HTTP methods and content types; limits on size, page length and rate; API inventory; trust in data from other APIs.
- **Not in scope (owner):** contract, status codes and error formats → sqa-api-test. Pages in a browser → sqa-web-security-test.

**Coverage map, OWASP API Security Top 10 2023:**

| Category | Executed by |
|---|---|
| API1 Broken Object Level Authorization (BOLA) | sqa-permission-test, sqa-tenant-isolation-test |
| API2 Broken Authentication | sqa-login-security-test, sqa-session-security-test |
| API3 Broken Object Property Level Authorization | This skill (steps 2 and 3) |
| API4 Unrestricted Resource Consumption | This skill (step 5), by configuration only |
| API5 Broken Function Level Authorization (BFLA) | sqa-permission-test |
| API6 Unrestricted Access to Sensitive Business Flows | sqa-business-security-test |
| API7 Server Side Request Forgery | sqa-injection-test |
| API8 Security Misconfiguration | sqa-security-config-test |
| API9 Improper Inventory Management | This skill (step 6) |
| API10 Unsafe Consumption of APIs | This skill (step 7) |

## 2. When to activate
- The project has an API that a browser, an app or a partner uses.
- New endpoints, a new version, a new partner, or a change to request models.

## 3. Required inputs
- The endpoint inventory of sqa-api-test, the specification when it exists.
- Accounts for each role, tokens from real sign-ins.
- The documented limits; the fields that only the server or an admin may set.

**Preconditions:**
- The inventory exists. Without it, ask for that task first.
- Write requests act on registered test records.

## 4. Workflow
1. **Fill the map:** each category is selected, not applicable or not authorised, with the reason.
2. **Protected fields.** Take a normal create and update request. Add one field at a time that the role may not set, such as `role`, `status`, `price`, `owner_id`, `verified`. Read the record again: an ignored field is fine, a stored one is not.
3. **Excess data.** Compare each response with what its screen needs and its role may see. Look for hashes, tokens, internal notes, other people's contact data. Filtering in the client does not count.
4. **Methods and types.** Send the methods that the endpoint does not document. Try `OPTIONS` first. `DELETE` and `PUT` go only to your own test record and only when authorised. A wrong `Content-Type` gets 415 or 400. A method override header does not open a closed method.
5. **Limits, without load.** Read the documented or configured rate limit and the limit headers. Ask for one page with a size above the maximum, and one request slightly above the size limit. Never send a burst to find a limit.
6. **Inventory.** Compare the specification, the observed traffic and the routes in the source. List endpoints that are undocumented, old versions that still answer, and test or debug endpoints.
7. **Partner data.** In the partner's sandbox or with a mocked reply, return a wrong type, an over-long value and markup. The application checks it like user input.
8. **GraphQL,** when used: field-level access per role, and whether introspection and depth limits follow the policy. One query of moderate depth, no heavy ones.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | A documented request with permitted fields | 2xx, stored as sent |
| Negative | The same request with `role: admin` | Ignored or 4xx; the stored role is unchanged |
| Negative | An undocumented method | 405 or 404, and nothing changes |
| Negative | A list request by a low role | Only fields that role may see |
| Boundary / edge | Page size at maximum and maximum + 1 | Accepted; then refused or cut to the maximum |
| Boundary / edge | Protected field nested, in an array, or spelled in another case | Ignored as well |
| Boundary / edge | Field sent twice, or as `null` | Clear rule, no bypass |
| Boundary / edge | The old version of a fixed endpoint | Same protection, or switched off |

## 5. Validation rules
- A 200 is not proof that a protected field was stored. Read the record again.
- A missing limit is confirmed only from configuration or documentation.
- Judge excess data against the role matrix or the screen's need, and name the field.

**Failure classification:** a stored protected field, or a response with data the role must not see, is a **Confirmed Vulnerability**. No visible rate limit is a **Potential Vulnerability**. An undocumented but protected endpoint is a **Security Observation**.

## 6. Dependencies
sqa-api-test (inventory, request replay), the skills of the map, sqa-threat-model (scope gate), sqa-risk-score, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/owasp-api-<YYYYMMDD>.md`:
```
| API category | Status | Skill | Report | Findings |
| Method | Endpoint | Role | Check | Field or limit | Expected | Actual | Class | Bug ID | Evidence |
```
**Evidence:** request and response as text, the record read again, tokens named by variable.
**Reporting:** one finding per cause. The same unprotected model on ten endpoints is one finding with ten places.

## 8. Limitations and safety
- No flooding, no fuzzing, no large queries. Limits that only load would show are reported as not executed.
- Partner systems are never tested, only the handling of their replies.
- Inventory from traffic is incomplete by nature. Say how it was built.

## 9. Example
`PATCH /api/me` with `{"name": "QA", "credit_limit": 99999}` returns 200.
- **Read again:** `credit_limit` is 99999.
- **Expected:** only an admin sets this field.
- **Class:** Confirmed Vulnerability, API3:2023. The account is registered and preserved.

## 10. Quality criteria
- All ten categories have a status.
- Every write endpoint in scope was tried with at least one protected field.
- Every claim about a limit names its source.
