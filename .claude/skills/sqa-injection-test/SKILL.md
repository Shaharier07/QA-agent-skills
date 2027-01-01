---
name: sqa-injection-test
description: Use when input could be treated as code, a query, a path or an address - cross-site scripting (stored, reflected, DOM), SQL and NoSQL injection, server-side request forgery, path traversal, template, header or CSV formula injection - in forms, URL parameters, API fields, imports or search, on an authorised environment.
---

# Skill: Injection Security Testing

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
Shows whether the application treats input as data, everywhere it ends up.
- **In scope:** cross-site scripting (XSS), SQL injection, NoSQL injection, server-side request forgery (SSRF), path traversal, and formulas in exports. OWASP A05:2025 Injection, A01:2025 for SSRF and path access, API7:2023.
- **Not in scope (owner):** ordinary validation messages → sqa-functional-test. Content of uploaded files → sqa-upload-security-test. Extracting data through a weakness → forbidden (`sqa-security-scope §2`).

## 2. When to activate
- Free text that other people see, search and filter fields, sorting parameters, file names, URLs typed by users, imports and exports.
- A change in templates, queries, the editor component or the file download.

## 3. Required inputs
- The inventory of inputs and of every place where each value is shown, mailed, exported or used.
- Test accounts for the writer and for the reader of the value.
- For SSRF: an address on a host in scope whose requests the tester can see. For path traversal: a harmless marker file that the team placed outside the public folder.

**Preconditions:**
- The gate allows `input-probe`, and `request-forgery` for SSRF.
- Probes go only into fields whose content no real user sees.
- Queries that change data get no SQL probe at all. Use read endpoints.

## 4. Workflow
1. **Map input to output:** field → storage → every page, role, email, PDF, export and log that shows it.
2. **Context first.** Send a unique plain marker such as `qa7731`, and see where it appears: text, attribute, script, address, style.
3. **XSS.** Send a harmless probe that fits the context:
   - `<b>qa7731</b>` and `"'><i>qa7731</i>` show whether markup is escaped;
   - only when it is not escaped, one probe that writes the marker to the browser console of your own session proves that script runs. Nothing else is ever executed.
   Look at the value as the other role too, in lists, details, emails and exports.
4. **SQL injection,** on a read endpoint:
   - a single quote, then two quotes: an error followed by a normal answer is a sign;
   - a condition that is always true against one that is always false, on your own marked record: different results are the proof.
   Stop there. No data is read through it, no delays, no second statement.
5. **NoSQL injection:** send an object where text is expected, such as `{"$ne": null}`, in a search field. Never in a sign-in form of a real account. Expected: 400, or the text taken literally.
6. **SSRF,** where the server fetches an address (webhook, image by URL, link preview): give the address of the host in scope. Then a redirect from there, and another port of the same host. Never internal addresses, cloud metadata or foreign hosts. When the rule should block internal addresses, verify it from configuration.
7. **Path traversal,** in download and file parameters: ask for the marker file with `../`, encoded and doubled. Never for system files. Without a marker file, record only how the path is handled.
8. **Exports:** a value that starts with `=`, `+`, `-` or `@` opens as text, not as a formula. Use `=1+1`.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | A name with quotes, apostrophes, `<`, `&`, emoji, such as `O'Neil & Söhne <Ltd>` | Stored and shown exactly, everywhere |
| Positive | A permitted image address | Fetched |
| Negative | Markup probe in a text field | Shown as text, in every output |
| Negative | True and false condition in a search parameter | Same handling, no difference in the result |
| Negative | Object instead of text in JSON | 400, no change in the result |
| Negative | `../` with the marker file | 400 or 404 |
| Boundary / edge | Probe at the maximum length, cut in the middle | Still escaped |
| Boundary / edge | Value entered on the web and shown in the app, an email or a PDF | Escaped there too |
| Boundary / edge | Allowed formatting in a rich-text editor | Permitted tags stay, attributes that run code are removed |

## 5. Validation rules
- Reflected text is no XSS. Unescaped markup is a sign. A script that ran is the proof.
- An error page after a quote is a sign, not a proof.
- Refused input that is a valid name is a functional bug, not security.
- Each probe carries its own marker, so that a result can be assigned.

**Failure classification:** script ran, the condition changed the result, or the server fetched a refused address or file: **Confirmed Vulnerability**. Only a sign: **Potential Vulnerability**. Error text with a query or a path: report it through sqa-data-exposure-test.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-functional-test (field rules), sqa-api-test (requests), sqa-data-exposure-test, sqa-risk-score, sqa-test-data-registry (every record with a probe is registered).

## 7. Output format
`artifacts/reports/injection-<YYYYMMDD>.md`:
```
| Input | Output place | Role that sees it | Probe (marker) | Expected | Actual | Class | Bug ID | Evidence |
```
**Evidence:** the request, the relevant part of the response or page source as text, and a screenshot of the effect with the marker. For SQL: both conditions side by side.
**Reporting:** the finding names the input, the place where it takes effect, and the missing protection: output encoding, parameters in the query, or an allow-list.

## 8. Limitations and safety
- Manual, targeted probes. No scanner and no long lists of payloads, unless `active-scan` or `fuzzing` is authorised.
- No attempt to get around a filter or firewall once it has refused the harmless probe. Report that the filter answered, not the code.
- Records with probes stay, marked and registered. Tell the coordinator, because they appear in other agents' lists.

## 9. Example
A vendor saves the shop description `<b>qa7731</b>`. The admin list shows **qa7731** in bold.
- **Sign:** markup is not escaped in the admin list, while the public page escapes it.
- **Proof:** a second test description writes `qa7731` to the console when the admin test account opens the list.
- **Class:** Confirmed Vulnerability, stored XSS, A05:2025.

## 10. Quality criteria
- Each input was checked in every output, not only on the page where it was entered.
- No probe could change or read foreign data.
- Every confirmed finding has a proof, not only an error message.
