---
name: sqa-upload-security-test
description: Use when users can upload, import or attach files and the risk of a dangerous file matters - type and content checks, renamed or double extensions, file names, size limits, SVG or HTML with script, who can open a stored file, and how it is served - on an authorised environment and with harmless test files.
---

# Skill: File Upload Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category file-upload` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows whether an uploaded file can harm the application or another user, or be read by the wrong one.
- **In scope:** type checks by content, file names, size limits, active content, storage address, access, response headers of downloads. OWASP A05:2025, A08:2025, A01:2025.
- **Not in scope (owner):** whether the file is processed correctly → sqa-file-test. Roles in general → sqa-permission-test.

## 2. When to activate
- Avatars, documents, product images, imports, chat attachments, backups that can be uploaded.
- A change in the upload component, storage or CDN.

## 3. Required inputs
- Every upload place, with its permitted types, sizes and number of files.
- Two accounts that must not see each other's files.
- How files are stored and served: same host, own host, signed links.

**Preconditions:**
- `file-upload` is authorised.
- All test files are made for the test and harmless. No malware, no web shell, no archive bomb. The EICAR test file only when the user agreed to test the virus scanner.

## 4. Workflow
1. **List** the upload places and their rules. An unwritten rule is a Question.
2. **Make the files:** a valid one per type; text renamed to `.jpg`; an image with a wrong type in the request; names with two extensions, spaces, `../`, very long and non-Latin names; an SVG and an HTML file that only show the text `qa7731`.
3. **Upload through the page,** then send the same request directly with the client checks left out.
4. **Read the file again.** Where is it, under which name, with which `Content-Type`, `Content-Disposition` and `X-Content-Type-Options`?
5. **Active content.** Open the SVG or HTML test file by its address. It must download, or be shown on a separate host, or not run script.
6. **Access.** Open the address of a private file as the other account and when logged out. Look at how guessable the address is.
7. **Replace and remove.** A new avatar does not leave the old private file open to everyone. The delete function only with authorisation (`sqa-test-data-preservation §7`).
8. **Size.** One file just below and one just above the limit. Never a file that is meant to fill the disk.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Valid file of each permitted type | Stored, shown, downloadable by its owner |
| Negative | Text file named `photo.jpg` | Refused by the server |
| Negative | `report.pdf.html`, or an HTML file with an image type in the request | Refused, or served as a download |
| Negative | The private address opened by another account | 403 or 404 |
| Boundary / edge | Size at the limit, and one byte above | Accepted; refused with a clear message |
| Boundary / edge | Name with `../`, 255 characters, Arabic or Bangla letters | Stored under a safe name; the shown name is right |
| Boundary / edge | Empty file, or the same file twice | Documented behaviour, no error page |
| Boundary / edge | Expired signed link | Refused |

## 5. Validation rules
- Accepting a strange file is no proof of harm. Show what happens when it is opened.
- A check in the browser alone does not count.
- Check every upload place. They often use different code.

**Failure classification:** script runs on the application's host, or a private file opens for the wrong account: **Confirmed Vulnerability**. A wrong type is stored but served safely: **Security Observation**. Stored on the same host with an unclear type: **Potential Vulnerability**.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-file-test (function), sqa-injection-test (file names shown on pages), sqa-security-config-test (headers), sqa-risk-score, sqa-test-data-registry (uploaded files are test data).

## 7. Output format
`artifacts/reports/file-upload-security-<YYYYMMDD>.md`:
```
| Upload place | File | Sent type | Stored as | Served with | Who can open it | Expected | Actual | Class | Bug ID | Evidence |
```
**Evidence:** the test file itself, the response headers of the download as text, and a screenshot of the opened file.
**Reporting:** name the upload place and the missing control: content check, safe name, separate host or access check.

## 8. Limitations and safety
- Uploaded files stay and are registered with their address.
- The virus scanner, and processing on the server, can only be judged by their visible result.
- No file that could harm the tester, the server or another user.

## 9. Example
An SVG with the text `qa7731` and a script that writes the same marker to the console is uploaded as an avatar.
- **Expected:** refused, or served as a download.
- **Actual:** opened at the application's own host, and the marker appears in the console of the test browser.
- **Class:** Confirmed Vulnerability, stored XSS through an upload, A05:2025.

## 10. Quality criteria
- Every upload place was tested through the page and directly.
- Each stored file has a recorded address, type and access result.
- All test files are harmless and kept with the evidence.
