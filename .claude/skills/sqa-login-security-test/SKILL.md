---
name: sqa-login-security-test
description: Use when the security of signing in has to be tested beyond a working login - password policy, password reset and recovery links, account enumeration, lockout and attempt limits, multi-factor authentication and its bypasses, remembered devices, sign-up and email verification, or single sign-on handling - on an authorised environment.
---

# Skill: Authentication Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category authentication` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows whether someone can become another user, or skip a step of proving who they are.
- **In scope:** sign-in, sign-up, password rules, change and reset, lockout, MFA, recovery codes, remembered devices, and the application's side of single sign-on. OWASP A07:2025 Authentication Failures, API2:2023 Broken Authentication.
- **Not in scope (owner):** the baseline checks of login and bad tokens → sqa-permission-test steps 7 and 8; do not repeat them, cite them. Sessions after sign-in → sqa-session-security-test. What a signed-in role may do → sqa-permission-test.

## 2. When to activate
- The threat model rates account takeover as a risk, or the build changed login, reset, MFA or sign-up.
- Reports such as "the reset link works twice" or "the code is not asked on the phone app".

## 3. Required inputs
- Test accounts with readable mailboxes or code generators, registered in the registry.
- The documented policy: password rules, lockout limit, link and code lifetime, MFA rules.
- `max_login_attempts` from the scope file.

**Preconditions:**
- The accounts are test accounts that may be locked. Never use a shared or real account.
- Somebody can unlock them. Otherwise the lockout check is Blocked.

## 4. Workflow
1. **Map the flows:** every way to sign in or recover access, on every client (web, mobile, API, admin).
2. **Messages and timing.** Compare the answers for a known and an unknown account at sign-in, sign-up and reset: text, status, and obvious differences in time.
3. **Password rules.** Test on sign-up, change and reset: the limits of the length, a password equal to the email, a very common one. The server decides, so send the request directly too.
4. **Change of password or email:** asks for the current password, and informs the old address.
5. **Reset link.** Used once, expires, belongs to one account, and is replaced by a newer one. The host in the link does not follow a changed `Host` header.
6. **Attempt limits.** Count wrong attempts up to `max_login_attempts` on one test account and stop. When the documented limit is higher, read it from configuration and report it as not executed.
7. **MFA.**
   - Open a protected page and call an endpoint after the password but before the code.
   - Reuse a code, use an old one, and use the code of another test account.
   - Turn MFA off: it needs a fresh proof.
   - Look for a client or path that never asks for the code.
8. **Single sign-on.** Check only the application's side: `state` is present and checked, the return address is fixed, and a cancelled sign-in leaves no session.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Correct password and code | Signed in once, with a new session |
| Positive | Reset with a fresh link | New password works, old one fails |
| Negative | Unknown and known email with a wrong password | The same message and status |
| Negative | A used, expired or replaced reset link | Refused, and nothing changes |
| Negative | Protected page between password and MFA code | Refused |
| Boundary / edge | Password length at minimum − 1, minimum, maximum, maximum + 1 | Accepted or refused as documented; never cut silently |
| Boundary / edge | Last attempt before and first after the lockout limit, when within the allowed attempts | Lockout exactly as documented |
| Boundary / edge | Two reset links requested; the older one used | Refused |
| Boundary / edge | Email with capitals, spaces or `+tag` | One account, no takeover by a look-alike |

## 5. Validation rules
- Judge against the documented policy. Without one, the gap is a Question with a recommendation, not a Fail.
- A time difference is a sign only after several alternating measurements, and stays a Potential Vulnerability.
- After a password change or reset, check what happened to the old sessions (sqa-session-security-test).

**Failure classification:** a second account opened, or a step skipped, is a **Confirmed Vulnerability**. A missing attempt limit that could not be tested within the allowed number is a **Potential Vulnerability**. A weak but documented policy is a **Security Observation**.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-permission-test (baseline, accounts), sqa-session-security-test, sqa-notification-test (delivery of the emails), sqa-risk-score, sqa-test-data-registry (accounts and passwords).

## 7. Output format
`artifacts/reports/authentication-security-<YYYYMMDD>.md`:
```
| Flow | Client | Check | Expected (source) | Actual | Class | Bug ID | Evidence |
Attempts used per account: … of … authorised · accounts locked / unlocked: …
```
**Evidence:** status and message as text, the time of each step, a screenshot of the state. Links, codes and passwords are named by variable (`sqa-test-data-preservation §6`).
**Reporting:** one finding per weak flow, with all clients it affects.

## 8. Limitations and safety
- No password guessing, no lists of leaked passwords, no cracking. Attempt limits are respected exactly.
- No test against an identity provider. It is a third party.
- A screenshot of a mailbox shows only test messages.

## 9. Example
After the password, the site asks for a code. Without entering it, the tester opens `/account/orders` directly.
- **Expected:** back to the code page.
- **Actual:** 200 with the orders of the test user.
- **Control case:** without the password step, the same address leads to sign-in.
- **Class:** Confirmed Vulnerability, A07:2025.

## 10. Quality criteria
- Every way to sign in or recover access was listed, and each has results or a reason.
- No account was locked that the plan did not name.
- The server was tested directly, not only the form.
