---
name: sqa-security-config-test
description: Use when the security settings of a web application or API have to be reviewed - security headers, CORS, cookie flags, TLS and HTTPS redirects, debug mode, default accounts or pages, directory listings, exposed files, version disclosure, or environment configuration - by reading what the application already returns and the project's own files.
---

# Skill: Security Misconfiguration Review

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
Finds unsafe settings by reading, not by attacking.
- **In scope:** headers, CORS, cookie flags, TLS, redirects to HTTPS, debug output, default pages, exposed files of the project, environment configuration, token claims. OWASP A02:2025, API8:2023.
- **Not in scope (owner):** versions with known weaknesses → sqa-dependency-check. Secrets in files → sqa-secret-scan. Personal data in responses → sqa-data-exposure-test.

## 2. When to activate
- Every security assessment: this is its cheapest and safest part.
- A new host, proxy, CDN, framework version or container image.

## 3. Required inputs
- The hosts in scope, and a list of representative pages: public, sign-in, sensitive, API, static file, error.
- The configuration files, when the user gave access to the project.
- The name of the session cookie, and the origins that are trusted.

**Preconditions:**
- `passive` is authorised for each host.
- It is known which layer adds the headers. Staging often differs from production.

## 4. Workflow
1. **Save the headers** of each representative page with one normal request. The file is the evidence.
   ```
   curl -sS -o /dev/null -D headers.txt "<URL>"
   python3 .claude/skills/sqa-security-config-test/scripts/check_http_security.py headers headers.txt --url "<URL>" --session-cookie <name> --sensitive
   ```
   The tool is offline. Use `--sensitive` only for pages with private data.
2. **CORS.** Repeat one API request with `Origin: https://untrusted.example.test`, and pass the same value with `--origin-sent`. Then once with an origin that only looks like the trusted one.
3. **Tokens.** `check_http_security.py jwt --env <variable>` decodes your own token and lists its claims and lifetime.
4. **HTTPS.** HTTP leads to HTTPS, no page mixes in HTTP content, the certificate fits the host and is not about to expire. Read the protocol versions with the tools that are present, one normal connection per version.
5. **Errors and debug.** One missing page and one harmless wrong parameter. No stack trace, debug bar or framework page.
6. **Known addresses.** Ask once for the few addresses that this stack would expose by mistake, taken from the project's own files, such as its health, metrics or API documentation page. No list of guesses.
7. **Files of the project,** when provided: debug flags, default credentials, open storage, wide CORS rules, containers that run as root, and differences between the example environment file and the documentation.
8. **Judge the effect.** For each gap: what does it make possible here?

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Sign-in page over HTTPS | Headers and flags as required |
| Positive | API call from the trusted origin | Allowed |
| Negative | API call from an untrusted origin with credentials | No permission in the CORS headers |
| Negative | HTTP address | Redirect to HTTPS before any cookie is set |
| Negative | Missing page | Plain 404 without internals |
| Boundary / edge | Headers on the error page, a file download, and the API, not only on the home page | The same protection |
| Boundary / edge | An origin such as `trusted.example.test.untrusted.test` | Refused |
| Boundary / edge | Staging differs from production | Named as a limit of the result |

## 5. Validation rules
- A missing header is not a vulnerability by itself. Say what it would have prevented here.
- The tool reads what one response contained. Repeat for each kind of page.
- CORS only matters where a browser sends credentials or private data comes back.

**Failure classification:** gaps without a shown effect are **Security Observations**. A readable secret file, a debug page with data, or CORS that lets a foreign origin read private data of the test user is a **Confirmed Vulnerability** once shown.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-data-exposure-test, sqa-secret-scan, sqa-session-security-test (uses this tool), sqa-risk-score.

## 7. Output format
`artifacts/reports/security-configuration-<YYYYMMDD>.md`:
```
| Host | Page type | Item | Found | Recommended | Effect here | Class | Evidence file |
```
**Evidence:** the saved header files, unchanged, except those with a session cookie, which stay local. A screenshot only where something is visible.
**Reporting:** group the same missing header into one row with all hosts. Recommendations name the setting.

## 8. Limitations and safety
- Read-only. No port scans, no lists of common file names, no tests of the provider's systems.
- Default credentials are looked for in the project's files and never tried on a host.
- Settings that only an administrator of the server can see are reported as not checked.

## 9. Example
`GET /api/me` with `Origin: https://untrusted.example.test` returns that origin in `Access-Control-Allow-Origin` and allows credentials.
- **Tool:** Potential Vulnerability.
- **Proof:** a local page on another origin reads the test user's profile in the test browser.
- **Class:** Confirmed Vulnerability, A02:2025.

## 10. Quality criteria
- Every kind of page was checked, not only the start page.
- Every row says what the gap means here.
- No observation is presented as a vulnerability.
