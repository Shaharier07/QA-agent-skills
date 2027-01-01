---
name: sqa-issue-tracking
description: Use when reading or updating a project's issue list (Excel workbook, Google Sheet or issue tracker) - before adding a newly found bug, when checking whether a finding duplicates an existing issue, when recording a new issue with its evidence Reference links, when updating an existing issue's status after retesting, or when checking that every issue record carries its standard fields and evidence.
---

# Skill: Issue Management (Issue List)

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first. This skill is steps 2 and 8 of the *Issue Evidence Workflow* (sqa-evidence-integrity §1).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Role
Senior QA issue management. It owns the **issue list**:
- finding the right worksheet;
- duplicate detection;
- recording genuinely new issues with their evidence links;
- updating existing ones as allowed.

The test-case workbook rows are written by sqa-screenshot `write_refs`. Writes are done only by the run's **named writer** (hero §8); every other agent uses this skill read-only (`load_issues`, `find_duplicates`, `next_id`).

## 2. Rules
- **Locate the issue list** in the project resource folder: an `*.xlsx` whose sheets have an issue-ID column and a description column. If there are several candidates, or none, ask; never create a fresh workbook silently.
  - **Google Sheet:** use the Google Sheets connector (it must be authorised), with the same rules. URLs are written as plain text links, never file chips.
  - **Issue tracker** (Jira, GitHub Issues, Linear…): use its connector or API with the same rules: duplicate search, standard fields, and the Reference links in the tracker's evidence/link field or the description. Without access, writes are **Blocked** and the issues stay in the bug register.
- Read **every** worksheet before writing. Header rows are not always row 1: find the row that holds the ID and description headers.
- Learn the existing columns, ID format and status vocabulary (read the distinct values in the Status column). Use them; never introduce a parallel scheme.
- Pick the worksheet by how the workbook is already organised (by module, panel, platform or sprint, or one "Issues" sheet). If the right sheet is unclear, ask.
- **Duplicate check before every new issue:**
  - Compare the finding with all existing issues on module and feature, description, reproduction steps, expected/actual behaviour and the existing screenshots.
  - `find_duplicates` gives candidates; you decide by reading each candidate's steps and opening its evidence.
  - **Same defect → skip it:** no new record and no new screenshots; report `finding → existing ID`.
  - Only the retest workflow (sqa-regression-test) adds status, notes and evidence to an existing record, and only with authorisation for issue-list updates.
  - If an existing record has no evidence at all, report it; add evidence only with that authorisation.
  - Different defect → new issue.
- Preserve existing issue IDs, rows, columns, sheet names and formatting. Never delete or overwrite a record without written authorisation. History is appended (notes), never replaced.
- **New ID:**
  - team run: from the reserved block in `artifacts/run-context.md`;
  - alone: `next_id`, the next number after the highest existing ID in the same format (`BUG-041` → `BUG-042`), unique across all sheets.
- **Reference column** (the rule is owned by sqa-drive-upload):
  - it holds **only direct links**, one per line: the verified Drive URL per file, else its local `file:///` link, else nothing;
  - never filenames, paths, descriptions or "Screenshot attached";
  - the designated column is the workbook's existing evidence/reference column; if it has only a Drive-URL/link column, that one. A `Reference` column is appended only when the workbook has neither.
  - If the workbook also has a separate Drive URL column, it receives the Drive URLs only. No other new evidence columns are added.
  - Upload failures and access problems go to the notes column (when it exists) and the report, never into the Reference cell.
- Back up the workbook before the first write of a run, and reopen it after saving to verify.
- openpyxl drops embedded images and charts. If the workbook has any, warn and work on a copy; do not save over the original.

## 3. Fields — the standard issue output
Every new issue carries these 20 items:

| # | Item | # | Item |
|---|---|---|---|
| 1 | Issue ID | 9 | Severity |
| 2 | Module | 10 | Priority |
| 3 | Feature | 11 | Original screenshot |
| 4 | Issue title | 12 | Annotated screenshot |
| 5 | Description | 13 | Combined screenshot (if any) |
| 6 | Steps to reproduce | 14 | Google Drive URL(s) |
| 7 | Expected result | 15 | Excel / issue-file Reference (the links written) |
| 8 | Actual result | 16 | Evidence verification status (`COMPLETED` / `BLOCKED at <step>: <reason>`) |
| 17 | Preconditions (state, role, settings before step 1) | 19 | Reproducibility (Always / Intermittent n of m) |
| 18 | Environment (environment, build, client) | 20 | Recommended remediation (what to change, or "for the developers to decide") |

Items 5 and 6 name the test data by its registry names, environment and IDs (the `summary` of sqa-test-data-registry). Credentials are named by variable, never written out (`sqa-test-data-preservation §6`).

**A security issue** also names its class, OWASP category, CVSS 3.1 vector with reasoning, and validation status (`sqa-security-scope §5`, `sqa-security-scope §8`). They go into the description when the workbook has no column for them.

They are written into the workbook only where it has a matching column (matched by header name, case and spacing ignored). All 20 always appear in the bug register and the report. Columns the workbook lacks are **not** added, except the one Reference column (when none exists) and `Retest Notes` for retest history.

## 4. Code (Python + openpyxl)
```python
import openpyxl, shutil, datetime, difflib, re
from copy import copy
from openpyxl.styles import Alignment
# Needs reference_links(), bad_reference_lines() and DRIVE_RE from sqa-drive-upload §5: load that block first.

ROLES = {  # role -> accepted header names (normalised: lower case, single spaces)
    "id": ["issue id", "bug id", "id", "issue no", "bug no", "ticket id"],
    "module": ["module", "panel", "section"], "feature": ["feature", "feature name", "page", "screen"],
    "title": ["issue title", "title", "summary"],
    "description": ["issue description", "description", "issue", "bug description", "details"],
    "steps": ["steps to reproduce", "steps", "reproduction steps", "test steps"],
    "expected": ["expected result", "expected"], "actual": ["actual result", "actual"],
    "preconditions": ["preconditions", "precondition", "pre-conditions", "pre conditions"],
    "environment": ["environment", "test environment", "env"],
    "reproducibility": ["reproducibility", "reproducibility status", "reproducible", "frequency"],
    "remediation": ["recommended remediation", "remediation", "recommended fix", "suggested fix"],
    "severity": ["severity"], "priority": ["priority"], "status": ["status", "issue status", "bug status"],
    "reference": ["reference", "screenshot reference", "evidence", "evidence link", "evidence links", "screenshot", "screenshots", "attachment", "attachments"],
    "url": ["google drive url", "drive url", "drive link", "url", "link"],
    "evidence_status": ["evidence status", "evidence verification status"],
    "notes": ["retest notes", "remarks", "notes", "comments", "comment", "qa remarks"],
}
APPENDABLE = {"reference": "Reference", "notes": "Retest Notes"}
_backed_up = set()
norm = lambda v: re.sub(r"[\s_]+", " ", str(v or "")).strip().lower()

def _header(ws, scan=15):
    """(header_row, {role: column}) or (None, None) when the sheet is not an issue sheet."""
    for r in range(1, min(ws.max_row, scan) + 1):
        names = {norm(c.value): c.column for c in ws[r] if c.value is not None}
        cols = {role: next((names[a] for a in alts if a in names), None) for role, alts in ROLES.items()}
        if cols["id"] and (cols["description"] or cols["title"]):
            if not cols["description"]: cols["description"] = cols["title"]
            return r, {k: v for k, v in cols.items() if v}
    return None, None

def load_issues(xlsx):
    wb = openpyxl.load_workbook(xlsx, data_only=True); out = []
    for ws in wb.worksheets:
        hr, cols = _header(ws)
        if not hr: continue
        for r in range(hr + 1, ws.max_row + 1):
            rec = {k: ws.cell(r, c).value for k, c in cols.items()}
            if rec.get("id") not in (None, ""): out.append({"sheet": ws.title, "row": r, **rec})
    return out

def find_duplicates(issues, module, description, threshold=0.6):
    """Candidates only - confirm by reading the steps and opening the existing evidence."""
    hits = []
    for i in issues:
        score = max(difflib.SequenceMatcher(None, norm(description), norm(i.get(k))).ratio() for k in ("description", "title"))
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

def _append_col(ws, hr, cols, role):
    c = ws.max_column + 1; ws.cell(hr, c, APPENDABLE[role]); ws.cell(hr, c)._style = copy(ws.cell(hr, c - 1)._style)
    cols[role] = c; return c

def _ref_col(ws, hr, cols):
    """The designated evidence column: reference, else the Drive/link column, else a new 'Reference' column."""
    return cols.get("reference") or cols.get("url") or _append_col(ws, hr, cols, "reference")

def _put_links(cell, links, first=None):
    cell.value = "\n".join(links) or None
    cell.hyperlink = (first or links[0]) if links else None   # Excel allows one hyperlink per cell; every link stays visible as text
    if links: a = cell.alignment; cell.alignment = Alignment(horizontal=a.horizontal, vertical=a.vertical, wrap_text=True)

def add_issue(xlsx, sheet, record, files=(), verified_drive=None, root="SQA-Evidence"):
    """record: {role: value}, at least id and description/title; files: the issue's Annotated/Combined filenames.
    Returns (row, links, local_fallbacks). Named writer only."""
    links, local = reference_links(record["id"], files, verified_drive, root) if files else ([], [])
    if norm(record["id"]) in {norm(i["id"]) for i in load_issues(xlsx)}:
        raise ValueError(f"{record['id']} already exists - a duplicate is skipped, a retest uses update_issue")
    wb = _open(xlsx); ws = wb[sheet]; hr, cols = _header(ws)
    if not hr: raise ValueError(f"sheet {sheet!r} has no issue header")
    ref = _ref_col(ws, hr, cols)
    last = max([r for r in range(hr + 1, ws.max_row + 1) if ws.cell(r, cols["id"]).value not in (None, "")], default=hr)
    row = last + 1
    for c in range(1, ws.max_column + 1):                   # copy formatting from the row above
        ws.cell(row, c)._style = copy(ws.cell(last, c)._style)
    for role, val in record.items():
        if role in cols and role not in ("reference", "url"): ws.cell(row, cols[role], val)
    _put_links(ws.cell(row, ref), links)
    drive = [l for l in links if DRIVE_RE.fullmatch(l)]
    if "url" in cols and cols["url"] != ref and drive: _put_links(ws.cell(row, cols["url"]), drive)
    if bad_reference_lines(ws.cell(row, ref).value): raise ValueError("Reference cell would hold non-links")
    wb.save(xlsx)
    chk = openpyxl.load_workbook(xlsx)[sheet]; c = chk.cell(row, ref)
    if str(chk.cell(row, cols["id"]).value) != str(record["id"]) or (c.value or "") != "\n".join(links) \
       or (links and (c.hyperlink is None or c.hyperlink.target != links[0])):
        raise RuntimeError("verification after save failed")
    return row, links, local

def update_issue(xlsx, issue_id, status, note, files=(), verified_drive=None, root="SQA-Evidence"):
    """Authorised retest update of an existing issue: status set, note and links appended, history kept.
    Returns (sheet, row, links, legacy_lines); legacy_lines = earlier non-link text kept in the Reference cell (report it)."""
    links, _ = reference_links(issue_id, files, verified_drive, root) if files else ([], [])
    wb = _open(xlsx)
    for ws in wb.worksheets:
        hr, cols = _header(ws)
        if not hr: continue
        row = next((r for r in range(hr + 1, ws.max_row + 1) if norm(ws.cell(r, cols["id"]).value) == norm(issue_id)), None)
        if row is None: continue
        if "notes" not in cols: _append_col(ws, hr, cols, "notes")
        if "status" in cols: ws.cell(row, cols["status"], status)
        old = ws.cell(row, cols["notes"]).value
        ws.cell(row, cols["notes"], (f"{old}\n" if old else "") + f"[{datetime.date.today()}] {note}")
        legacy = []
        if links:
            ref = _ref_col(ws, hr, cols)
            prev = [l.strip() for l in str(ws.cell(row, ref).value or "").splitlines() if l.strip()]
            legacy = bad_reference_lines("\n".join(prev))   # earlier non-link text is preserved, never rewritten
            merged = prev + [l for l in links if l not in prev]
            _put_links(ws.cell(row, ref), merged, first=next(l for l in merged if l not in legacy))
        expect = {cols[c]: ws.cell(row, cols[c]).value for c in ("status", "notes") if c in cols}
        if links: expect[ref] = ws.cell(row, ref).value
        wb.save(xlsx)
        chk = openpyxl.load_workbook(xlsx)[ws.title]
        if any(chk.cell(row, c).value != v for c, v in expect.items()):
            raise RuntimeError("verification after save failed")
        return ws.title, row, links, legacy
    raise KeyError(f"{issue_id} not found in any sheet")
```

## 5. Steps
1. Locate the issue list; `load_issues` → note the sheets, ID format, status values and the Reference column.
2. For each finding: `find_duplicates` → read and open each candidate → decide duplicate or new. Record the decision (`finding → existing ID`, or `new`). Duplicates stop here.
3. New issues: the evidence and upload come first (sqa-screenshot, sqa-drive-upload). Then, as the named writer, `add_issue` on the right sheet with the verified Drive URLs. It builds and checks the links and verifies after saving.
4. Retests (authorised): `update_issue` with the workbook's own status value and a note stating the verdict and the build.
5. Re-read the workbook: every Reference cell holds only verified links to this issue's files, and no other cell changed. Report any legacy non-link text kept in old records.

## 6. Output
- Workbook updated (backup alongside it)
- Report table:
  ```
  | Finding | Decision (new / duplicate of ID) | Issue ID | Sheet | Row | Status | Reference links (Drive / local) | Evidence status |
  ```
- The 20-item standard issue output per new issue (bug register)
- Counts: new issues added, duplicates skipped, existing issues updated (authorised)
