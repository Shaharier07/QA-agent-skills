# SQA evidence integrity rules

Every confirmed issue is backed by evidence that a reader can open, and every issue record links to it. These rules apply to every QA skill and agent in this project.
- Owners of the details: sqa-screenshot, sqa-evidence-naming, sqa-drive-upload, sqa-issue-tracking.
- When a finding may be called confirmed: `sqa-quality-gates.md`.
- Other files cite a section here as `sqa-evidence-integrity §<n>`.

## 1. Issue Evidence Workflow
**Mandatory and automatic** for every newly found, confirmed, reportable issue, whichever agent or skill finds it, without waiting to be asked.

| # | Step | Done by |
|---|---|---|
| 1 | **Validate:** preserve the failed test's data first (`sqa-test-data-preservation §5`); reproduce; classify the cause (sqa-root-cause when unclear). A non-app failure leaves the workflow. | finder |
| 2 | **Duplicate check** against the issue list (`find_duplicates`, read-only; open the candidates' evidence). A duplicate stops here: `finding → existing ID`, no record, no screenshots. | finder |
| 3 | **Issue ID** from the finder's block in `artifacts/run-context.md` (alone: `next_id`). Link the preserved test data to it. | finder |
| 4 | **Screenshots:** the original at the relevant viewport and state, an annotated copy, and a combined image when one image cannot explain the issue (sqa-screenshot). Each passes the quality check of §5, or is rejected and regenerated. | finder |
| 5 | **Names and folders** per sqa-evidence-naming; nothing overwritten. | finder |
| 6 | **Drive upload** of the annotated and combined images to the designated folder; verify name, folder, size and access (sqa-drive-upload). | finder |
| 7 | **Reference column:** the issue's direct links only (§2) in the issue record and the test-case row. | named writer |
| 8 | **Issue record** with the standard fields (sqa-issue-tracking `add_issue`; test-case row `write_refs`), verified after saving. | named writer |
| 9 | **Completeness check:** files exist and belong to the issue, screenshots pass §5, annotations correct, every link opens the right file, Reference cells hold only links, the test data is preserved and linked. | sqa-evidence-checker |
| 10 | **Return** the issue with its standard issue output (sqa-issue-tracking §3) and its evidence status. | finder (files, links) · writer (record) |

- **Evidence status** per issue: `COMPLETED` (all steps verified) or `BLOCKED at <step>: <reason>` (e.g. `BLOCKED at upload: Drive connector not authorised`). An issue is *evidence-complete* only when `COMPLETED`.
- A blocked step never stops the rest: keep the local evidence, use local links, continue, and report the blocker.
- Working alone, you do every step yourself.
- When the finding has no screen (an API, a database, a background job), step 4 captures the non-visual evidence of §4 instead, and the evidence status says so.
- Never invent or alter evidence or references.

## 2. Excel, issue files and Drive
Owners: sqa-issue-tracking, sqa-screenshot, sqa-drive-upload.
- **Preserve the workbook:**
  - keep sheets, columns, formatting and data, and back up before writing;
  - use the existing columns and never add duplicates. The one Reference column is appended only when none exists.
- **Test-case workbooks:**
  - only the Actual Result, Execution Status, Bug ID and Reference column of executed rows are written (sqa-screenshot `write_refs`);
  - new test cases are appended rows, never edits of existing ones.
- **Reference column rule** (owner: sqa-drive-upload). A Reference cell holds **only direct clickable file links**, one per line:
  1. the verified direct Google Drive file URL;
  2. if the upload failed, a verified local `file:///` link to the existing file in `SQA-Evidence/`;
  3. if neither is accessible, nothing.
- **Never in a Reference cell:** filenames without links, plain descriptions, "Screenshot attached", "Drive upload failed", markdown link labels, unverified URLs, non-clickable paths.
- **Before saving:** every link is checked (the file exists and belongs to that issue). Failures go to the notes and the report.
- **Drive:** never invent a Drive URL, and never report an upload or a link as working before it was verified.

## 3. Minimum bug content
Every confirmed bug carries at least the following, inside the standard issue output (sqa-issue-tracking §3):
- **Reproduction:** exact steps from a stated starting state, and the test data used, by registry name, ID and environment (`sqa-test-data-preservation §5`).
- **Results:**
  - the expected result, and where it comes from (requirement, rule, specification, consistent behaviour elsewhere);
  - the actual result, as observed values rather than impressions.
- **Environment:**
  - application and build;
  - environment and URL or app version;
  - browser, device and OS, or client;
  - role and account name (never the password).
- **Evidence:** screenshots, and the logs or excerpts of §4.
- **Severity** and **priority**, on the project's scales or the defaults in `sqa-agent-coordination §8`.
- **Reproducibility:** Always, or Intermittent with the attempt count (e.g. 3 of 5), or Once (then it stays an Observation, `sqa-quality-gates §1`).

## 4. Evidence beyond screenshots
Keep the evidence that proves the actual result, wherever it applies. Record every value exactly as it appears. Nothing is masked, in text or in images, personal data included (§5). In text, a password, token or key is named by its registry variable, which leads to the exact value; it is neither written out nor replaced by asterisks (`sqa-test-data-preservation §6`).
- **API:** the request (method, endpoint, relevant headers, body) and the response (status, relevant body).
- **Storage:** the read-only query and its result (sqa-database-tester).
- **Performance:** the measurements, the conditions and the tool used.
- **Automation:** the failing test, its stack trace, the run report and the run's screenshot, trace or video, if the framework keeps one.
- **Logs:** console and network errors, server log lines when access is given.

**Originals stay.** Original screenshots, logs, saved responses and tool outputs are never edited, overwritten or removed. A repeat gets a new file. Each piece of evidence names its test case and, for a bug, its issue ID.

## 5. Screenshot preservation policy (zero tolerance)
> **Permanent rule:** "All evidence screenshots must preserve 100% of the original visible application information. Blurring, masking, hiding, redacting, pixelating, or covering any screenshot information is strictly prohibited. Annotations must only highlight issues without obstructing original content."

**Applies to** every evidence image, whichever agent, skill, mode or project produces it:
- originals, annotated copies, combined and before/after images, comparison and diff images, retests, exploratory captures;
- images linked from or attached to a workbook, a report or a tracker.

It covers everything visible, including names, email addresses, phone numbers, IDs, addresses, transactions, amounts and anything that looks sensitive or confidential.

**Never:**
- blur, pixelate, mask or redact, or put a box, fill or overlay (solid or translucent) on the screenshot;
- replace values with asterisks or placeholder text, or hide or change application content before the capture;
- use a tool's masking or privacy option (e.g. the `mask` option of a screenshot function);
- crop relevant content away, resize, or save with lossy compression;
- edit, overwrite or re-save the original.

**Always:**
1. Save the original first, untouched.
2. Build the annotated copy from the **saved original**, never from a second capture, at the original resolution.
3. Put labels in blank space beside the screenshot, and outlines, arrows and number markers only on its empty areas.
4. Compare the two files: the annotations are the only difference (sqa-screenshot `evidence_image.py verify`).

**Quality check** of every screenshot, before it is submitted, uploaded or linked:

| Question | Must be |
|---|---|
| Is any text blurred? | No |
| Is any information masked or hidden? | No |
| Is any UI element covered by an annotation? | No |
| Is any relevant content missing? | No |
| Is the screenshot cropped unnecessarily? | No |
| Is the resolution sufficient to read every value? | Yes |
| Is the bug clearly identifiable? | Yes |
| Does the annotated copy preserve all the original information? | Yes |

One wrong answer **rejects** the image. Regenerate the annotated copy from the untouched original; when the original itself is defective, capture it again. Defective evidence is never submitted, and never accepted silently. No agent can waive this policy, sqa-lead and sqa-manager included.

**Text evidence follows the same principle.** Logs, request and response excerpts, query results and reports show every value as recorded, without asterisks or placeholders. Passwords, tokens and keys are named by their registry variable (`sqa-test-data-preservation §6`). The same holds when text evidence is rendered into a page to be captured.
