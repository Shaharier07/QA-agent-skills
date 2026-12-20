---
name: qa-issue-management
description: Use when reading or updating a project's issue list / bug list Excel workbook - before adding a newly found bug, when checking whether a finding is a duplicate of an existing issue, when updating an existing issue's status after retesting, or when writing screenshot filenames and Google Drive URLs into issue records.
---

# Skill: Issue Management (Issue List Excel)

## 1. Role
Senior QA issue management. Owns the **issue list** workbook in the project resource folder: finding the right worksheet, duplicate detection, adding genuinely new issues, updating existing ones. (Test-case workbook rows are updated by qa-screenshot-annotation.)

## 2. Rules
- Locate the issue list in the project resource folder (`*.xlsx` whose sheets have an issue-ID column and a description column). If there are several candidates, or none, ask; never create a fresh workbook silently.
- Read **every** worksheet before writing. Header rows are not always row 1: find the row that holds the ID and description headers.
- Learn the existing columns, ID format and status vocabulary (read the distinct values in the Status column). Use them; never introduce a parallel scheme.
- Pick the worksheet by how the workbook is already organised (by module, panel, platform, sprint, or one "Issues" sheet). If the right sheet is unclear, ask.
- **Duplicate check before every add**: compare the finding with all existing issues on module, feature, description, steps, expected/actual and the existing screenshots. `find_duplicates` gives candidates; you decide by reading the candidate's steps and opening its screenshot. Same defect → update the existing issue (status/notes/evidence); different defect → new issue.
- Preserve existing issue IDs, rows, columns, sheet names and formatting. Never delete or overwrite a record without written authorisation. History is appended (notes), not replaced.
- New ID: the next number after the highest existing ID in the same format (`BUG-041` → `BUG-042`), unique across all sheets.
- Reference column: exact evidence filenames per **qa-evidence-naming**, `; `-separated, no paths. Every name must exist on disk.
- Drive URL: the verified URL from **qa-drive-evidence**, written as a normal URL (text plus hyperlink), never a link chip. If the workbook has no URL column, add one at the end. Never invent a URL; if upload failed, leave the cell empty and report it.
- Back up the workbook before the first write of a run; reopen after saving to verify.
- openpyxl drops embedded images and charts. If the workbook has any, warn and work on a copy; do not save over the original.
- If the issue list is a Google Sheet, use the Google Sheets connector (it must be authorised). Write URLs as plain text, never insert a file chip.

## 3. Fields
Write these where the workbook has a matching column (matched by header name, case and spacing ignored): Issue ID, Module, Feature, Issue Description / Title, Steps to Reproduce, Expected Result, Actual Result, Severity, Priority, Status, Screenshot Reference, Google Drive URL, Remarks / Retest Notes. Columns the workbook lacks are not added, except Screenshot Reference, Drive URL and Retest Notes, which are appended at the end when missing.

## 4. Code (Python + openpyxl)
```python
import openpyxl, shutil, datetime, difflib, os, re
from copy import copy

ROLES = {  # role -> accepted header names (normalised: lower case, single spaces)
    "id": ["issue id", "bug id", "id", "issue no", "bug no", "ticket id"],
    "module": ["module", "panel", "section"], "feature": ["feature", "feature name", "page", "screen"],
    "description": ["issue description", "description", "issue", "title", "summary", "bug description", "issue title"],
    "steps": ["steps to reproduce", "steps", "reproduction steps", "test steps"],
    "expected": ["expected result", "expected"], "actual": ["actual result", "actual"],
    "severity": ["severity"], "priority": ["priority"], "status": ["status", "issue status", "bug status"],
    "reference": ["screenshot reference", "screenshot", "reference", "evidence", "attachment", "screenshots"],
    "url": ["google drive url", "drive url", "drive link", "url", "link", "evidence url", "evidence link"],
    "notes": ["retest notes", "remarks", "notes", "comments", "comment", "qa remarks"],
}
APPENDABLE = {"reference": "Screenshot Reference", "url": "Google Drive URL", "notes": "Retest Notes"}
_backed_up = set()
norm = lambda v: re.sub(r"[\s_]+", " ", str(v or "")).strip().lower()

def _header(ws, scan=15):
    """(header_row, {role: column}) or (None, None) when the sheet is not an issue sheet."""
    for r in range(1, min(ws.max_row, scan) + 1):
        names = {norm(c.value): c.column for c in ws[r] if c.value is not None}
        cols = {role: next((names[a] for a in alts if a in names), None) for role, alts in ROLES.items()}
        if cols["id"] and cols["description"]:
            return r, {k: v for k, v in cols.items() if v}
    return None, None

def load_issues(xlsx):
    wb = openpyxl.load_workbook(xlsx, data_only=True); out = []
    for ws in wb.worksheets:
        hr, cols = _header(ws)
        if not hr: continue
        for r in range(hr + 1, ws.max_row + 1):
            rec = {k: ws.cell(r, c).value for k, c in cols.items()}
            if rec.get("id") not in (None, ""):
                out.append({"sheet": ws.title, "row": r, **rec})
    return out

def find_duplicates(issues, module, description, threshold=0.6):
    """Candidates only - confirm by reading steps and opening the existing screenshot."""
    hits = []
    for i in issues:
        score = difflib.SequenceMatcher(None, norm(description), norm(i.get("description"))).ratio()
        if module and norm(module) == norm(i.get("module")): score += 0.1
        if score >= threshold: hits.append((round(score, 2), i["id"], i["sheet"], i.get("description")))
    return sorted(hits, reverse=True)

def next_id(issues, prefix="BUG-"):
    nums = [(m.group(1), int(m.group(2))) for i in issues if (m := re.fullmatch(r"([A-Za-z]+-?)(\d+)", str(i["id"]).strip()))]
    if not nums: return f"{prefix}001"
    p, n = max(nums, key=lambda t: t[1]); width = max(len(re.sub(r"\D", "", str(i["id"]))) for i in issues if re.search(r"\d", str(i["id"])))
    return f"{p}{n + 1:0{width}d}"

def _open(xlsx):
    if xlsx not in _backed_up:
        shutil.copy2(xlsx, f"{xlsx}.bak_{datetime.datetime.now():%Y%m%d_%H%M%S}"); _backed_up.add(xlsx)
    return openpyxl.load_workbook(xlsx)

def _ensure_cols(ws, hr, cols, roles):
    for role in roles:
        if role not in cols:
            c = ws.max_column + 1; ws.cell(hr, c, APPENDABLE[role])
            ws.cell(hr, c)._style = copy(ws.cell(hr, c - 1)._style); cols[role] = c
    return cols

NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*_[A-Za-z0-9]+_[A-Za-z0-9]+_"
                     r"(Actual|Annotated|Combined|Retest|RetestAnnotated)_\d{2,}\.png")  # same as qa-evidence-naming

def _check_files(files, evidence_root):
    for f in files:
        m = NAME_RE.fullmatch(f)
        if not m: raise ValueError(f"bad evidence filename {f!r}")
        sub = "Retesting" if m.group(1).startswith("Retest") else "Issues"
        if not os.path.isfile(os.path.join(evidence_root, sub, f.split("_", 1)[0], f)): raise FileNotFoundError(f)

def _set_url(cell, urls):
    if not urls: return
    cell.value = "\n".join(urls)
    cell.hyperlink = urls[0]  # shortcut: Excel allows one hyperlink per cell; extra URLs stay as visible text

def add_issue(xlsx, sheet, record, files, urls=(), evidence_root="SQA-Evidence"):
    """record: {role: value} with at least id and description. Returns the new row number."""
    _check_files(files, evidence_root)
    existing = {norm(i["id"]) for i in load_issues(xlsx)}
    if norm(record["id"]) in existing: raise ValueError(f"{record['id']} already exists - update it instead")
    wb = _open(xlsx); ws = wb[sheet]; hr, cols = _header(ws)
    if not hr: raise ValueError(f"sheet {sheet!r} has no issue header")
    cols = _ensure_cols(ws, hr, cols, ["reference", "url"] if urls else ["reference"])
    last = max([r for r in range(hr + 1, ws.max_row + 1) if ws.cell(r, cols["id"]).value not in (None, "")], default=hr)
    row = last + 1
    for c in range(1, ws.max_column + 1):  # copy formatting from the row above (or the header if the sheet is empty)
        ws.cell(row, c)._style = copy(ws.cell(last, c)._style)
    for role, val in record.items():
        if role in cols: ws.cell(row, cols[role], val)
    ws.cell(row, cols["reference"], "; ".join(files))
    if urls: _set_url(ws.cell(row, cols["url"]), list(urls))
    wb.save(xlsx)
    chk = openpyxl.load_workbook(xlsx)[sheet]
    if str(chk.cell(row, cols["id"]).value) != str(record["id"]) or (chk.cell(row, cols["reference"]).value or "") != "; ".join(files):
        raise RuntimeError("verification after save failed")
    return row

def update_issue(xlsx, issue_id, status, note, files=(), urls=(), evidence_root="SQA-Evidence"):
    """Retest result for an existing issue: status set, note and evidence appended, history kept."""
    _check_files(files, evidence_root)
    wb = _open(xlsx)
    for ws in wb.worksheets:
        hr, cols = _header(ws)
        if not hr: continue
        row = next((r for r in range(hr + 1, ws.max_row + 1) if norm(ws.cell(r, cols["id"]).value) == norm(issue_id)), None)
        if row is None: continue
        cols = _ensure_cols(ws, hr, cols, ["notes"] + (["reference"] if files else []) + (["url"] if urls else []))
        if "status" in cols: ws.cell(row, cols["status"], status)
        old = ws.cell(row, cols["notes"]).value
        ws.cell(row, cols["notes"], (f"{old}\n" if old else "") + f"[{datetime.date.today()}] {note}")
        if files:
            prev = [p for p in str(ws.cell(row, cols["reference"]).value or "").split("; ") if p]
            ws.cell(row, cols["reference"], "; ".join(prev + [f for f in files if f not in prev]))
        if urls:
            prev_u = [u for u in str(ws.cell(row, cols["url"]).value or "").split("\n") if u]
            _set_url(ws.cell(row, cols["url"]), prev_u + [u for u in urls if u not in prev_u])
        wb.save(xlsx)
        return ws.title, row
    raise KeyError(f"{issue_id} not found in any sheet")
```

## 5. Steps
1. Locate the workbook; `load_issues` → note sheets, ID format, status values.
2. For each finding: `find_duplicates` → read and open each candidate → decide duplicate or new. Record the decision (`finding → existing ID` or `new`).
3. Duplicate / retest: `update_issue` with the workbook's own status value (e.g. Fixed → the workbook's "Fixed"/"Closed"; Still Reproducible → "Reopen"/"Open") and a note stating the verdict and build.
4. New: evidence and Drive upload first, then `next_id` → `add_issue` on the right sheet.
5. Re-read the workbook: every reference names a file on disk, every URL is the verified one, no other cell changed.

## 6. Output
- Workbook updated (backup alongside it)
- Report table: `| Finding | Decision (new / duplicate of ID) | Issue ID | Sheet | Row | Status | Files | Drive URL |`
- Counts: new issues added, existing issues updated, duplicates skipped
