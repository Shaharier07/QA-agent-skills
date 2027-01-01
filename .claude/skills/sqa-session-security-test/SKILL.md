---
name: sqa-session-security-test
description: Use when sessions and tokens have to be tested in depth - JSON Web Token validation, token expiry and refresh token lifecycle, logout that really ends access, session fixation, cookie flags, concurrent sessions, and sessions after a password, role or account change - on an authorised environment.
---

# Skill: Session & Token Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category session` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows whether a session can be stolen, kept alive or reused when it should be over.
- **In scope:** cookies, access and refresh tokens, JWT validation, expiry, logout, fixation, concurrent sessions, sessions after account changes. OWASP A07:2025, API2:2023.
- **Not in scope (owner):** the baseline check of logout, idle time and tabs → sqa-permission-test step 8; cite it. Signing in → sqa-login-security-test. Forged requests from another site → sqa-web-security-test.

## 2. When to activate
- The application uses tokens, "remember me", several devices, or a separate API.
- The build changed sign-in, token handling, the gateway or the cookie settings.

## 3. Required inputs
- Two test accounts and two separate clients (browser profiles or devices).
- Documented lifetimes: access token, refresh token, idle time, maximum session, number of sessions.
- A short lifetime in the test environment, when it can be set with permission.

**Preconditions:**
- Only your own sessions are used. A token of somebody else is never touched, even when it is visible.
- Changing a lifetime is a shared setting and needs explicit permission.

## 4. Workflow
1. **Inventory.** Where does the session live (cookie, local storage, memory, header)? Which values change at sign-in?
2. **Cookies and claims.** Save the sign-in response headers and run `check_http_security.py headers` with `--session-cookie`, and `check_http_security.py jwt --env <variable>` for a token (sqa-security-config-test). Both are offline.
3. **Token validation.** With your own token, send: one changed character in the payload, the signature removed, `alg` set to `none`, an expired token, a token of another environment. Each must give 401.
4. **Expiry.** Use a token just before and just after its expiry. A change of the client's clock makes no difference.
5. **Refresh.** A refresh gives a new access token. When rotation is documented, the old refresh token fails, and using it again ends the whole chain.
6. **Logout.** Save the request of a protected page, log out, and repeat it with the old cookie, access token and refresh token.
7. **Fixation.** Note the session ID before sign-in. It must change at sign-in and when rights increase.
8. **Account changes.** Change the password, the role and the status of the account in client A, then use client B.
9. **Concurrent sessions.** Sign in on both clients. Behaviour follows the rule. "Sign out everywhere" works.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Valid token within its lifetime | Access |
| Positive | Refresh within the allowed time | New token; work continues |
| Negative | Changed, unsigned, expired or foreign token | 401, and no data in the body |
| Negative | Old cookie or token after logout | 401 on the server, not only a redirect in the browser |
| Negative | Refresh token used twice when rotation applies | Refused |
| Boundary / edge | One second before and after expiry, allowing the documented clock tolerance | Accepted, then refused |
| Boundary / edge | Logout in one tab while another tab sends a request | The other tab ends at its next request |
| Boundary / edge | Role lowered during a session | New rights at the documented moment |

## 5. Validation rules
- An access token that stays valid until its short expiry after logout is common. It is a finding when the documentation promises more, or when the lifetime is long.
- A decoded token proves nothing about the server. Only the server's answer does.
- Repeat every failure with a fresh session.

**Failure classification:** access with a changed, unsigned or ended session is a **Confirmed Vulnerability**. A missing flag on a session cookie is a **Potential Vulnerability**, and on any other cookie a **Security Observation**.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-security-config-test (offline header and token check), sqa-permission-test (baseline), sqa-risk-score, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/session-security-<YYYYMMDD>.md`:
```
| Item | Lifetime documented / observed | Stored where | Flags |
| Check | Client | Expected | Actual (status) | Class | Bug ID | Evidence |
```
**Evidence:** status and timing of each request, claim names but never the token, and the state of both clients. Tokens are named by variable.
**Reporting:** group by cause: one missing server check is one finding, even when many pages show it.

## 8. Limitations and safety
- No guessing of signing keys, and no attempt to take over a session of another person.
- Long lifetimes that cannot be shortened are reported as read from the token, not as observed.
- Raw files that hold tokens stay local (`sqa-test-data-preservation §6`).

## 9. Example
The tester logs out, then sends the old refresh token to the refresh endpoint.
- **Expected:** 401.
- **Actual:** 200 with a new access token, 20 minutes after logout.
- **Class:** Confirmed Vulnerability. Control case: a made-up refresh token gives 401.

## 10. Quality criteria
- Every kind of session value in the inventory has expiry, logout and tampering results.
- Server answers were recorded, not only what the browser showed.
- No token appears in any report.
