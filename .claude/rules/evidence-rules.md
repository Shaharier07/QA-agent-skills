# Evidence rules

Every confirmed issue is backed by evidence that a reader can open, and every issue record links to it. These rules apply to every QA skill and agent in this project.
- Owners of the details: qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence, qa-issue-management.
- When a finding may be called confirmed: `quality-gates.md`.
- Other files cite a section here as `evidence-rules §<n>`.

## 1. Issue Evidence Workflow
**Mandatory and automatic** for every newly found, confirmed, reportable issue, whichever agent or skill finds it, without waiting to be asked.

| # | Step | Done by |
|---|---|---|
| 1 | **Validate:** reproduce; classify the cause (qa-failure-root-cause-analysis when unclear). A non-app failure leaves the workflow. | finder |
| 2 | **Duplicate check** against the issue list (`find_duplicates`, read-only; open the candidates' evidence). A duplicate stops here: `finding → existing ID`, no record, no screenshots. | finder |
| 3 | **Issue ID** from the finder's block in `artifacts/run-context.md` (alone: `next_id`). | finder |
| 4 | **Screenshots:** the original at the relevant viewport and state, an annotated copy, and a combined image when one image cannot explain the issue (qa-screenshot-annotation). | finder |
| 5 | **Names and folders** per qa-evidence-naming; nothing overwritten. | finder |
| 6 | **Drive upload** of the annotated and combined images to the designated folder; verify name, folder, size and access (qa-drive-evidence). | finder |
| 7 | **Reference column:** the issue's direct links only (§2) in the issue record and the test-case row. | named writer |
| 8 | **Issue record** with the standard fields (qa-issue-management `add_issue`; test-case row `write_refs`), verified after saving. | named writer |
| 9 | **Completeness check:** files exist and belong to the issue, annotations correct, every link opens the right file, Reference cells hold only links. | qa-evidence-validation-agent |
| 10 | **Return** the issue with its standard issue output (qa-issue-management §3) and its evidence status. | finder (files, links) · writer (record) |

- **Evidence status** per issue: `COMPLETED` (all steps verified) or `BLOCKED at <step>: <reason>` (e.g. `BLOCKED at upload: Drive connector not authorised`). An issue is *evidence-complete* only when `COMPLETED`.
- A blocked step never stops the rest: keep the local evidence, use local links, continue, and report the blocker.
- Working alone, you do every step yourself.
- When the finding has no screen (an API, a database, a background job), step 4 captures the non-visual evidence of §4 instead, and the evidence status says so.
- Never invent or alter evidence or references.

## 2. Excel, issue files and Drive
Owners: qa-issue-management, qa-screenshot-annotation, qa-drive-evidence.
- **Preserve the workbook:**
  - keep sheets, columns, formatting and data, and back up before writing;
  - use the existing columns and never add duplicates. The one Reference column is appended only when none exists.
- **Test-case workbooks:**
  - only the Actual Result, Execution Status, Bug ID and Reference column of executed rows are written (qa-screenshot-annotation `write_refs`);
  - new test cases are appended rows, never edits of existing ones.
- **Reference column rule** (owner: qa-drive-evidence). A Reference cell holds **only direct clickable file links**, one per line:
  1. the verified direct Google Drive file URL;
  2. if the upload failed, a verified local `file:///` link to the existing file in `SQA-Evidence/`;
  3. if neither is accessible, nothing.
- **Never in a Reference cell:** filenames without links, plain descriptions, "Screenshot attached", "Drive upload failed", markdown link labels, unverified URLs, non-clickable paths.
- **Before saving:** every link is checked (the file exists and belongs to that issue). Failures go to the notes and the report.
- **Drive:** never invent a Drive URL, and never report an upload or a link as working before it was verified.

## 3. Minimum bug content
Every confirmed bug carries at least the following, inside the standard issue output (qa-issue-management §3):
- **Reproduction:** exact steps from a stated starting state, and the test data used.
- **Results:**
  - the expected result, and where it comes from (requirement, rule, specification, consistent behaviour elsewhere);
  - the actual result, as observed values rather than impressions.
- **Environment:**
  - application and build;
  - environment and URL or app version;
  - browser, device and OS, or client;
  - role and account name (never the password).
- **Evidence:** screenshots, and the logs or excerpts of §4.
- **Severity** and **priority**, on the project's scales or the defaults in `agent-communication-rules §8`.
- **Reproducibility:** Always, or Intermittent with the attempt count (e.g. 3 of 5), or Once (then it stays an Observation, `quality-gates §1`).

## 4. Evidence beyond screenshots
Keep the evidence that proves the actual result, wherever it applies. Mask secrets in all of it: tokens, passwords, keys. Do not mask personal data.
- **API:** the request (method, endpoint, relevant headers, body) and the response (status, relevant body).
- **Storage:** the read-only query and its result (qa-database-validation-agent).
- **Performance:** the measurements, the conditions and the tool used.
- **Automation:** the failing test, its stack trace, the run report and the run's screenshot, trace or video, if the framework keeps one.
- **Logs:** console and network errors, server log lines when access is given.
