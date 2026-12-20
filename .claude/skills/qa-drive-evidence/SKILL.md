---
name: qa-drive-evidence
description: Use when annotated issue screenshots must be uploaded to a Google Drive folder, when an issue record needs its Google Drive evidence URL, or when checking that Drive evidence links are real, accessible and point to the right file.
---

# Skill: Google Drive Evidence

## 1. Role
Evidence storage and reference management. Uploads annotated issue images to the Drive folder the user provided and returns verified, normal URLs for the issue list.

## 2. Rules
- Upload **every annotated issue image** (`Annotated`, `Combined`, `RetestAnnotated` per **qa-evidence-naming**). Upload `Actual` files too only if the user asks.
- Use the Drive folder the user gave (a folder URL `https://drive.google.com/drive/folders/<folderId>` or an ID). Never pick a folder yourself; if none was given, ask.
- The Drive file name is **exactly** the local filename. Mirror the local layout: one subfolder per Issue ID inside the target folder (reuse it if it exists; search before creating).
- A URL is only reported after the upload succeeded **and** was verified. Never build, guess or reuse a URL for a file you did not verify.
- Write the URL as a normal URL (`https://drive.google.com/file/d/<fileId>/view`, or the `webViewLink` Drive returns). Never a smart chip, @-mention or embedded link chip.
- Do not change sharing permissions on your own. If the people who need the evidence cannot open it, report it and ask the user.
- If Drive is not connected, not authorised, or refuses the upload: keep the file locally, mark the upload `FAILED` with the reason, give the local path for later upload, and leave the Excel URL cell empty. Never say it was uploaded.

## 3. Tools
Use whatever Drive access the environment really has, in this order:
1. **Google Drive connector** (MCP tools named `*Google_Drive*`):
   - find or create the Issue ID subfolder: `search_files` with the parent folder ID and the folder name; if absent, `create_file` with `contentMimeType: application/vnd.google-apps.folder`, `title: <IssueID>`, `parentId: <target folder>`;
   - upload: `create_file` with `title: <exact filename>`, `parentId: <issue subfolder>`, `contentMimeType: image/png`, `disableConversionToGoogleType: true`, and `base64Content` set to a file reference `sha256:<hash>:<absolute path>` (hash from `shasum -a 256 <file>`), so the bytes are not typed out;
   - verify: `get_file_metadata` (name, parent, mime type `image/png`, size), `get_file_permissions` (who can open it).
2. **CLI already configured by the user** (`rclone`, `gdrive`): `rclone copyto <local> <remote>:<folder>/<IssueID>/<filename>`, then `rclone lsjson` / `rclone link` to verify and read the ID.
3. Neither is available: upload is `FAILED – no Drive access`; continue the run and list the files for manual upload.

## 4. Verification (every file)
- [ ] Upload call returned a file ID (no error)
- [ ] Metadata name equals the local filename, byte for byte
- [ ] Parent is the intended Issue ID subfolder of the provided folder
- [ ] Mime type is `image/png`; size equals the local file size where the tool reports it
- [ ] Permissions let the intended readers open it (otherwise report; do not change)
- [ ] URL built from the verified file ID, or Drive's own `webViewLink`

## 5. Output
Hand each verified URL to **qa-issue-management** for the issue record, and report:
```
| Issue ID | Filename | Upload | Drive URL | Access | Note |
| BUG-012 | BUG-012_Admin_Settings_Annotated_01.png | OK | https://drive.google.com/file/d/<id>/view | team can view | |
| BUG-013 | BUG-013_Vendor_Logo_Annotated_01.png | FAILED | – | – | connector not authorised; local: SQA-Evidence/Issues/BUG-013/… |
```
