---
name: sqa-drive-upload
description: Use when issue screenshots (annotated or combined) must be uploaded to the project's Google Drive folder, when an issue or test-case record needs its evidence links, when Drive is unavailable and local file links must be used instead, or when checking that evidence links are real, verified, accessible and point to the right file. Single owner of what may go into an Excel/issue-file Reference cell.
---

# Skill: Google Drive Evidence and Reference Links

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first. This skill is step 6–7 of the *Issue Evidence Workflow* (sqa-evidence-integrity §1).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Role
Evidence storage and reference management:
- uploads every issue's annotated and combined images to the project's authorised Drive folder;
- verifies the files and their access;
- builds the **Reference links**, the only content allowed in a Reference cell.

## 2. Rules
- **What is uploaded:** every `Annotated`, `Combined` and `RetestAnnotated` image (sqa-evidence-naming). `Actual` (original) files stay local unless the user asks for them on Drive too.
- **Where:** the Drive folder the user or project designated (a folder URL `https://drive.google.com/drive/folders/<folderId>` or an ID, recorded in `artifacts/run-context.md`).
  - Never pick a folder yourself. If none was given, ask; until then, uploads are `BLOCKED – no Drive folder`.
  - Organisation: one subfolder per Issue ID inside that folder. Reuse it if it exists; search before creating.
  - The Drive file name is **exactly** the local filename.
- **Only accepted images are uploaded:** each passed the quality check of sqa-evidence-integrity §5. Upload the PNG file itself, byte for byte: no conversion, compression, resizing or preview copy.
- **Success only when confirmed:** an upload counts only after the upload call returned a file ID **and** the metadata check (§4) passed. Never build, guess, shorten or reuse a URL for a file you did not verify. Never report an upload as successful before that.
- **Direct link:** `https://drive.google.com/file/d/<fileId>/view`, built from the verified file ID (or Drive's own `webViewLink` when it has that form). Never a folder link, a smart chip, an @-mention or a link label.
- **Access:** check who can open the file (`get_file_permissions`) against the intended readers recorded in run-context.md (e.g. the team's domain, named people).
  - Sharing is changed **only** as the user authorised in writing (who and which role), preferably on the issue folder.
  - Never "anyone with the link" unless the user explicitly asked for it.
  - If the intended readers cannot open it: record `access pending – <who>`, ask the user, and do not call the link working for them.
- **Drive unavailable** (not connected, not authorised, quota, refusal):
  - keep the file locally;
  - record `FAILED – <reason>`;
  - use the local file link fallback (§5).
  - The issue's evidence status stays `BLOCKED at upload` until the upload succeeds. Never say it was uploaded.

**Reference cell rule** (for issue lists and test-case workbooks, enforced by `reference_links` below):
| Priority | Content, per evidence file |
|---|---|
| 1 | the verified **direct Google Drive file URL** |
| 2 | Drive upload or link failed → a verified **clickable local file link** (`file:///` + absolute path; the file exists) |
| 3 | neither is accessible → nothing |

- Several files → one link per line in the same cell.
- **Never** in a Reference cell:
  - bare filenames;
  - non-link paths;
  - descriptions, "Screenshot attached" or "Drive upload failed";
  - markdown links;
  - unverified URLs.
- Failures and access problems go in the issue's notes column (if it has one) and in the report.
- Every link is checked before the workbook is saved: the file exists, it is an annotated or combined image (with its original beside it), and it belongs to this issue (its name starts with the issue ID).
- A local link works only for people who can reach that path on this machine or share. Say so in the report; it is a fallback, not a replacement for Drive.

## 3. Tools
Use whatever Drive access the environment really has, in this order:
1. **Google Drive connector** (MCP tools named `*Google_Drive*`):
   - **Issue subfolder:**
     - `search_files` with the parent folder ID and the folder name;
     - if absent, `create_file` with `contentMimeType: application/vnd.google-apps.folder`, `title: <IssueID>`, `parentId: <target folder>`.
   - **Upload:** `create_file` with:
     - `title: <exact filename>`, `parentId: <issue subfolder>`;
     - `contentMimeType: image/png`, `disableConversionToGoogleType: true`;
     - `base64Content` set to a file reference `sha256:<hash>:<absolute path>` (hash from `shasum -a 256 <file>`), so the bytes are not typed out.
   - **Verify:** `get_file_metadata` (name, parents, mime type, size, md5 checksum when returned), then `get_file_permissions` (who can open it).
   - **Share** (only as authorised): `share_file`.
2. **CLI already configured by the user** (`rclone`, `gdrive`):
   - `rclone copyto <local> <remote>:<folder>/<IssueID>/<filename>`;
   - then `rclone lsjson` (size, hash) and `rclone link` / the file ID to verify.
3. **Neither is available:** the upload is `FAILED – no Drive access`. Use local links, continue the run, and list the files for a later upload.

## 4. Verification (every uploaded file)
- [ ] The upload call returned a file ID (no error)
- [ ] The metadata name equals the local filename, byte for byte, and starts with the issue ID
- [ ] The parent is that issue's subfolder of the designated folder
- [ ] The mime type is `image/png`; size (and md5, when reported) equals the local file's (`os.path.getsize`, `md5 -q` / `md5sum`)
- [ ] The intended readers can open it, or `access pending` is recorded and reported
- [ ] The URL is the direct file URL built from the verified ID

## 5. Code (Python, no extra libraries): Reference links
```python
import os, re, pathlib
from urllib.parse import urlparse, unquote
NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*_[A-Za-z0-9]+_[A-Za-z0-9]+_"
                     r"(Actual|Annotated|Combined|Retest|RetestAnnotated)_\d{2,}\.png")   # same as sqa-evidence-naming
DRIVE_RE = re.compile(r"https://drive\.google\.com/file/d/[A-Za-z0-9_-]{10,}/view(?:\?[^\s]*)?")
LINKABLE = {"Annotated": "Actual", "Combined": None, "RetestAnnotated": "Retest"}   # type -> required original beside it

def evidence_file(name, root="SQA-Evidence"):
    m = NAME_RE.fullmatch(name)
    if not m: raise ValueError(f"bad evidence filename {name!r}")
    sub = "Retesting" if m.group(1).startswith("Retest") else "Issues"
    return m.group(1), os.path.abspath(os.path.join(root, sub, name.split("_", 1)[0], name))

def reference_links(issue_id, files, verified_drive=None, root="SQA-Evidence"):
    """Reference-cell links for one issue. files: its Annotated / Combined / RetestAnnotated filenames.
    verified_drive: {filename: direct Drive URL}, ONLY for uploads that passed the §4 checks.
    Returns (links, local_fallbacks): per file the Drive URL, else a file:// link to the existing local file."""
    verified_drive = verified_drive or {}
    links, local = [], []
    for f in files:
        etype, path = evidence_file(f, root)
        if etype not in LINKABLE: raise ValueError(f"{f}: only annotated or combined images are referenced")
        if f.split("_", 1)[0].lower() != str(issue_id).lower(): raise ValueError(f"{f} does not belong to {issue_id}")
        if not os.path.isfile(path): raise FileNotFoundError(path)
        orig = LINKABLE[etype]
        if orig and not os.path.isfile(path.replace(f"_{etype}_", f"_{orig}_")): raise FileNotFoundError(f"original of {f} missing")
        url = verified_drive.get(f)
        if url:
            if not DRIVE_RE.fullmatch(url): raise ValueError(f"not a direct Drive file URL: {url!r}")
            links.append(url)
        else:
            links.append(pathlib.Path(path).as_uri()); local.append(f)   # file:///…, spaces encoded
    return links, local

def bad_reference_lines(cell_value):
    """Lines of a Reference cell that are not direct links: [] means the cell is valid.
    Valid lines: a direct Drive file URL, or a file:/// link to a file that exists."""
    bad = []
    for line in (l.strip() for l in str(cell_value or "").splitlines()):
        if not line or DRIVE_RE.fullmatch(line): continue
        if line.startswith("file:///") and os.path.isfile(unquote(urlparse(line).path)): continue
        bad.append(line)
    return bad
```
The workbook writers call `reference_links` before every save: sqa-issue-tracking for issue lists, sqa-screenshot `write_refs` for test-case workbooks.

## 6. Output
Hand each issue's verified Drive URLs (`{filename: url}`) to the workbook writer, and report:
```
| Issue ID | Filename | Upload | Direct link | Access | Reference uses | Note |
| BUG-012 | BUG-012_Admin_Settings_Annotated_01.png | OK | https://drive.google.com/file/d/<id>/view | team can view | Drive | |
| BUG-013 | BUG-013_Vendor_Logo_Annotated_01.png | FAILED | file:///…/SQA-Evidence/Issues/BUG-013/BUG-013_Vendor_Logo_Annotated_01.png | this machine only | local | connector not authorised |
```
