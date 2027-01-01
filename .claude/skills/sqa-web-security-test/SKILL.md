---
name: sqa-web-security-test
description: Use when a web application needs a security assessment in the browser or a map of what was and was not covered against the OWASP Top 10 - cross-site request forgery, open redirects, clickjacking, unsafe client-side code, error handling and logging of security events - or when someone asks for OWASP testing of a website, on an authorised environment.
---

# Skill: OWASP Web Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category input-probe` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Gives every OWASP Top 10:2025 category an owner and a result, and runs the web checks that no other skill owns.
- **In scope:** the coverage map below; cross-site request forgery; open redirect; framing (clickjacking); unsafe handling of data in client-side code; behaviour on errors; whether security events are logged.
- **Not in scope (owner):** the skills named in the map. Endpoints without a page → sqa-api-security-test.

**Coverage map** (the OWASP Web Security Testing Guide 4.2 and ASVS 5.0.0 give the detailed requirements):

| OWASP Top 10:2025 | Executed by |
|---|---|
| A01 Broken Access Control | sqa-permission-test, sqa-tenant-isolation-test; cross-site requests and redirects: this skill |
| A02 Security Misconfiguration | sqa-security-config-test |
| A03 Software Supply Chain Failures | sqa-dependency-check |
| A04 Cryptographic Failures | sqa-data-exposure-test, sqa-security-config-test (TLS), sqa-secret-scan |
| A05 Injection | sqa-injection-test, sqa-upload-security-test |
| A06 Insecure Design | sqa-threat-model, sqa-business-security-test |
| A07 Authentication Failures | sqa-login-security-test, sqa-session-security-test |
| A08 Software or Data Integrity Failures | sqa-dependency-check, sqa-upload-security-test (unsafe file handling) |
| A09 Security Logging and Alerting Failures | This skill (is the event logged?), sqa-audit-trail-test (is the record right?) |
| A10 Mishandling of Exceptional Conditions | This skill, sqa-edge-case-test |

## 2. When to activate
- A security assessment of a web application, as its map.
- The build changed forms, redirects, embedding, error pages or client-side rendering.

## 3. Required inputs
- The threat model, the page inventory, the list of state-changing requests.
- Two test accounts; a local page that the tester serves, for cross-site checks.
- The cookie and header results of sqa-security-config-test.

**Preconditions:**
- The gate allows `input-probe` for the redirect, framing and error checks, and `request-forgery` for the cross-site checks.
- The state-changing requests act on registered test records.

## 4. Workflow
1. **Fill the map.** Mark each category *selected*, *not applicable* or *not authorised*, with the reason.
2. **Cross-site request forgery.** List requests that change something and rely on cookies.
   - Repeat one without its token, with an empty token, and with the token of another test session.
   - From a local test page on another origin, submit it in the browser of a signed-in test user.
   - Check that no GET request changes data.
3. **Open redirect.** Find parameters such as `next`, `return` or `url`. Give them another host that you own or that is reserved, such as `example.test`, in plain and encoded form.
4. **Framing.** Load a sensitive page in a frame on the local test page.
5. **Client-side code.** Find places where data from the address, storage or messages reaches the page. Check that a harmless marker is shown as text, and that `postMessage` handlers check the sender.
6. **Errors.** Cause ordinary errors: a missing record, a wrong type, an over-long value, a cancelled request. The page reveals no stack trace, query, path or version, and a failed check never grants access.
7. **Logging.** For failed sign-ins, refused access and permission changes: is there a record with who, what and when? This needs log or audit access; without it, Blocked.
8. **Close the map:** every category has a result or a reason.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | The form sent normally | Works, with its token |
| Positive | A redirect to an allowed page of the site | Followed |
| Negative | The same change from another origin | Refused, and the record is unchanged |
| Negative | `next=https://example.test/` | Ignored, or a clear leave-the-site page |
| Negative | The page in a foreign frame | Not displayed |
| Boundary / edge | `//example.test`, `/\example.test`, encoded slashes | Treated as foreign |
| Boundary / edge | Token older than the session, or form open in two tabs | Clear message, no lost input, no change without a valid token |
| Boundary / edge | An error in the middle of a permission check | Access refused, not granted |

## 5. Validation rules
- A missing token is no finding by itself. SameSite cookies or a custom header may protect the request. The change must really happen from the other origin.
- A redirect is a finding when the browser ends up on the foreign host.
- "Covered" in the map means executed in this run, with a link to the result.

**Failure classification:** a change made from another origin, or a browser sent to a foreign host, is a **Confirmed Vulnerability**. A frame that loads a page without sensitive actions is a **Security Observation**.

## 6. Dependencies
The skills of the map, sqa-threat-model (scope gate), sqa-page-coverage (pages and actions), sqa-risk-score, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/owasp-web-<YYYYMMDD>.md`:
```
| OWASP category | Status (executed / not applicable / not authorised / blocked) | Skill | Report | Findings |
| Check | Page or request | Expected | Actual | Class | Bug ID | Evidence |
```
**Evidence:** the request as text, the record before and after, and a screenshot of the result. The local test page is kept with the evidence.
**Reporting:** the map goes into the security section as it is, including what was not tested.

## 8. Limitations and safety
- The map shows what was tested. It is no certificate and no penetration test.
- The local test page is served only on the tester's machine, and never published.
- A forged request changes only your own test record.

## 9. Example
A local page submits `POST /profile/email` in the browser of a signed-in test user.
- **Expected:** refused.
- **Actual:** 200, and the email of the test user is changed.
- **Control case:** the same form without a session leads to sign-in.
- **Class:** Confirmed Vulnerability, A01:2025. The changed email belongs to a registered account, which is preserved.

## 10. Quality criteria
- All ten categories have a status and an owner.
- Every state-changing form in scope was tried from another origin, or the sample is named.
- Nothing is called covered without a result.
