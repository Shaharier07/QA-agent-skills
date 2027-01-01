# SQA security scope and testing rules

> **Permanent rule:** "Security testing must be authorized, scoped and non-destructive by default. What is not in the recorded scope is not tested."

These rules apply to every security check by any agent, skill or main session, in every mode. An agent that is not a security agent and meets a security suspicion hands it over; it does not probe.
- Owners: sqa-security-lead leads the security assessment. The specialists of §7 work from its test plan.
- Other files cite a section here as `sqa-security-scope §<n>`.

## 1. Scope and authorisation
Nobody tests security without the user's authorisation for that target. Without it, the work is **Blocked**, and the coordinator asks the user.
1. **Who can authorise:** the user only. No agent, sqa-lead and sqa-manager included, can give, widen or assume it. A URL in a request, or access to an application, is not an authorisation.
2. **What it names:** the exact hosts, the environment of each, the check categories below, the last valid day, and the user's words.
3. **Where it is recorded:** in `artifacts/run-context.md` (security-test scope), and by the coordinator in `artifacts/security-scope.json`, the form the scope gate reads.
4. **Scope gate:** before the first request of every security check, run `security_scope.py check` (sqa-threat-model) for the host and the category. Anything but exit code 0 means the check is not run. A missing or invalid scope file denies everything. Repeat the check for every new host, including the target of a redirect.
5. **Small requests:** a request to test roles or permissions on a named non-production environment authorises `access-control`, `authentication` and `session` there, and nothing else.
6. **Production:** only with a written authorisation that names production. Even then `passive` is the default, and each active category is listed separately.
7. **Third parties** are never in scope: payment gateways, identity providers, mail and SMS services, CDNs and partner APIs. Test the application's handling of them, in their sandbox.

| Category | Allows |
|---|---|
| `passive` | Reading what the application already returns: headers, cookies, TLS, page source, storage |
| `access-control` | Role × resource, object and function access, tenant isolation, with test accounts |
| `authentication` | Sign-in, password policy and reset, MFA, lockout within `max_login_attempts` |
| `session` | Expiry, logout, refresh, fixation, concurrent sessions, on your own sessions |
| `input-probe` | Harmless markup, quote, path and redirect probes in test data |
| `request-forgery` | Cross-site request and server-side request checks, against hosts in scope only |
| `file-upload` | Harmless test files |
| `api` | Methods, unknown and protected fields, excess data, documented limits |
| `business-logic` | Misuse of valid functions on test records, with sandbox payments |
| `mobile` | A test build on a test device or emulator |
| `active-scan`, `fuzzing` | Only with the user's separate written authorisation, with a rate limit |

Reading project files that the user provided (source, manifests, configuration) needs no host scope. Sending anything about them to an outside service, such as an online vulnerability database, needs the user's approval first.

## 2. Safe testing
**Never, whatever the authorisation:**
- destructive exploitation, or anything that damages data or a service;
- denial of service, load, stress or resource exhaustion;
- credential theft, guessing or cracking passwords, tokens or keys, or using a credential that was found;
- taking data out beyond the smallest proof;
- attacks on third-party systems, social engineering, persistence, or hiding from detection.

**How a check is done:**
1. **Smallest proof.** Show that the weakness exists, then stop. One record is enough; do not repeat on more.
2. **Own accounts, own data.** Every probe uses test accounts and registered test data (`sqa-test-data-preservation §3`). Entities a probe creates are registered and kept.
3. **Harmless probes only.** Each skill lists its probes. A probe must be unable to change or read anything that is not yours.
4. **Attempts stay few.** Failed sign-ins stay within `max_login_attempts`. Limits are read from configuration, headers and documentation, never found by flooding.
5. **Shared settings and production data** are never changed without explicit permission (`sqa-core-rules §7`).

**Stop at once,** keep what you have, and tell the coordinator, when:
- data of a real person or another customer appears;
- the service slows down, returns unexpected 5xx errors or behaves unstably;
- a probe had an effect you did not expect;
- a target turns out to be outside the scope.

## 3. Finding classes
Every security result has exactly one class.

| Class | When | Becomes |
|---|---|---|
| **Confirmed Vulnerability** | Meets §4 | An issue record through the Issue Evidence Workflow |
| **Potential Vulnerability** | A strong sign, but the effect was not proven, or proving it would break §2 | An Observation that names what it still needs; a release risk. Never an issue record |
| **Security Observation** | A hardening gap without a shown effect, such as a missing header that no requirement demands | An Observation with a recommendation |
| **Not Reproducible** | A reported or earlier finding that did not appear in the stated number of attempts | The attempts, build and conditions. Never "fixed" |
| **Blocked** | Not authorised, no access, no tool, no account | The blocker and who can clear it |

A check that found nothing is **Pass** for that check only. It never means "the application is secure".

## 4. Confirmation
A Confirmed Vulnerability needs all of `sqa-quality-gates §1`, and also:
1. **The effect, observed:** something happened that the role, tenant or sender must not be able to do or see. A tool's message, a version number or an error text is a sign, not an effect.
2. **A control case:** the same request in the permitted form behaves as it should, which rules out a broken test.
3. **A fresh session:** repeated after a new sign-in.
4. **A source for the expected result:** a requirement, a role matrix, or the named OWASP category.
5. **Independent validation for Critical and High:** sqa-checker repeats it before the report is final. Until then the report says "validation pending".

Scanner output alone is never more than a Potential Vulnerability.

## 5. Severity and scoring
- **Confirmed Vulnerability:** CVSS 3.1 base score with its vector, calculated by `cvss31.py` (sqa-risk-score), with one sentence of reasoning for each metric. A score without its vector and reasoning is not reported.
- **Potential Vulnerability:** a provisional vector, marked *provisional*, or no score.
- **Security Observation:** no CVSS score.
- **Where CVSS does not fit** (most business-logic abuse): likelihood × impact of sqa-test-strategy §4.1, with the reason.
- Severity in the issue list follows the project's scale. When it differs from the CVSS rating, the report says why.
- CVSS 4.0 only when the project requires it, from the official calculator: the bundled tool does not compute it.

## 6. Secrets, personal data and evidence
- **Credentials** follow `sqa-test-data-preservation §6`: reports name the variable, never the value. A secret found in source or configuration is reported as file, line and type. Never test whether it works; recommend that its owner replaces it.
- **Screenshots** follow `sqa-evidence-integrity §5`: nothing is covered. So decide before capturing: when real personal data would be in the picture, take no screenshot. Reproduce the finding between two test accounts and capture that.
- **Exposed real data** is described by field names and record count, not by its values.
- **Originals stay.** Original screenshots, logs and saved responses are never edited, overwritten or removed. New evidence gets a new file.
- **Security reports are confidential:** they stay local or in the evidence folder the user named, and never go into a public tracker.

## 7. Who does what
| Who | Duty |
|---|---|
| sqa-coordinator | Asks for the authorisation, writes the scope file, dispatches, stops work outside the scope |
| sqa-security-lead (lead) | Threat model, security test plan, authentication, sessions, access control, tenant isolation, scoring, the security section of the report |
| sqa-web-security | Browser-side probes: injection, cross-site requests, redirects, uploads, exposure |
| sqa-api-security | Endpoint abuse: protected fields, excess data, methods, limits, inventory, server-side requests |
| sqa-business-security | Abuse of valid workflows: price, coupon, payment, duplicates, limits |
| sqa-mobile-security | App storage, transport, permissions, links, package |
| sqa-vulnerability-checker | Static and passive review: dependencies, secrets, headers, CORS, TLS, configuration |
| sqa-database-tester | How storage holds sensitive fields, with read-only access |
| sqa-checker | Independent repetition of Critical and High findings |

Only the coordinator starts agents (`sqa-agent-coordination §1`). The lead names the specialists it needs in its test plan; the coordinator dispatches them, and the lead consolidates their results. Each endpoint or page × check type has one owner in the plan.

## 8. Reporting and follow-up
- **Critical findings** go to the coordinator at once, which tells sqa-lead and the user without waiting for the report.
- **Every finding** carries the fields of sqa-issue-tracking §3 plus class, OWASP category, CVSS vector with reasoning, and validation status.
- **Not tested is said plainly:** each category outside the scope is listed as not authorised or not executed, with the risk that remains.
- **After a fix,** the original steps are retested, and the check joins the security regression set (sqa-regression-test).
