---
name: sqa-screenshot
description: Use whenever any agent or skill finds a new confirmed bug, failure or defect, or a retest result needs evidence - automatically, without being asked - capturing the original screen at the relevant viewport, annotating a separate copy at the exact problem area (rectangle, circle, highlight, arrow, numbers, label with values) without blurring, masking or covering any information, combining related screenshots (expected vs actual, before/after, role vs role, desktop vs mobile, LTR vs RTL, steps) into one image, verifying the files, and writing the issue's Reference links into the test-case workbook. Mandatory for every confirmed issue.
---

# Skill: Screenshot & Annotation (Bug Evidence)

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first. This skill is step 4 of the *Issue Evidence Workflow* (sqa-evidence-integrity §1).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Skill Name
`sqa-screenshot` — Screenshot & Annotation / Bug Evidence

## 2. Description
Produces the visual evidence for a confirmed defect, all named per **sqa-evidence-naming**:
- the untouched **original** (`Actual`);
- an **annotated** copy, built from that original, that pinpoints the problem and keeps every original pixel of information;
- a **combined** image when one screenshot cannot explain it.

Uploads and links come from **sqa-drive-upload**, the issue record from **sqa-issue-tracking**. This skill writes the test-case workbook rows (`write_refs`).

## 3. Objective
A developer understands the defect from the annotated image alone, and can trace Test Case ID → Issue ID → annotated image → Reference link.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (sqa-evidence-integrity §1) **automatically**, whichever agent or skill found it. Evidence is never skipped because it is not the finder's speciality, and never waits for the user to ask.
- Excel: preserve all existing information. Update only Actual Result, Execution Status, Bug ID and the Reference column of the rows you executed. A Reference cell holds **only direct links** (sqa-drive-upload).
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

**When:**
- Every newly confirmed, reportable issue, after it was validated and checked for duplicates (sqa-evidence-integrity §1 steps 1–2). A duplicate of a known issue gets **no new screenshots**.
- Every retest (`Retest` / `RetestAnnotated`).
- An unconfirmed observation gets no bug evidence.

**Issue ID first:**
- in a team run, the next ID from your block in `artifacts/run-context.md`;
- working alone, `next_id` from sqa-issue-tracking;
- for retests, the existing ID.

**Filenames and folders:** exactly as **sqa-evidence-naming** defines (`[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png`, under `SQA-Evidence/Issues/<IssueID>/`, retests under `SQA-Evidence/Retesting/<IssueID>/`). `Actual` is the original. Never overwrite; take the next free Sequence.
```
SQA-Evidence/Issues/BUG-012/BUG-012_Order_TotalMobile390_Actual_01.png
SQA-Evidence/Issues/BUG-012/BUG-012_Order_TotalMobile390_Annotated_01.png
```

**Capture the original** (the page must be in the defective state at that moment):
1. **Viewport:** use the viewport (and theme, language, role) where the issue occurs. A mobile-only defect is captured at the mobile size, and the viewport goes in Feature.
2. **Context:** the problem element must be visible, with enough surroundings to recognise the page (title or header, the form or table it belongs to), and the complete relevant screen stays in the picture.
   - Full page for short pages.
   - A viewport shot when a full page would lose the state (open dropdown, modal, toast) or shrink the defect.
   - On very long pages, a viewport shot of the element in context.
3. Capture everything as the application shows it: no `mask` or privacy option, nothing hidden or replaced on the page first, PNG at the screen's own resolution.
4. Save `..._Actual_NN.png` untouched. The original is never edited, cropped or re-saved.
5. Read the position of each problem element in the same page state (needed for the marks below).

**Annotate a copy** (never the original, never a second capture) with this skill's tool, `scripts/evidence_image.py` (Python 3.9+ with Pillow 10.1+). It enforces the preservation policy (sqa-evidence-integrity §5):
- the saved original is placed unchanged, at 1:1, on a larger canvas;
- the label goes into blank space beside the screenshot;
- outlines, arrows and numbers are drawn only on empty pixels, so they pass behind text, icons and lines;
- the copy is then compared with the original pixel by pixel. A defective copy is `REJECTED` and deleted.
```bash
T=.claude/skills/sqa-screenshot/scripts/evidence_image.py      # or this skill's folder, when it is installed elsewhere
D=SQA-Evidence/Issues/BUG-012
python3 $T annotate $D/BUG-012_Order_TotalMobile390_Actual_01.png --scale 3 \
  --mark 296,512,74,20 --mark 296,460,74,20,circle \
  --label "Total 1,234.50 ≠ sum of lines 1,243.50 | /orders/42 › Summary"
# writes BUG-012_Order_TotalMobile390_Annotated_01.png beside it (Retest → RetestAnnotated) and prints ACCEPTED or REJECTED with the reasons
```
- **Mark the exact area,** one `--mark X,Y,W,H[,shape]` per part of the defect (e.g. two values that disagree):
  - `rect` (default);
  - `circle` for a small detail (icon, badge, single value);
  - `highlight` for a text range or region where one frame is unclear: a double outline, never a fill.
  - Several marks are numbered 1, 2, 3… automatically, and every mark gets its arrow.
- **Coordinates** are pixels of the screenshot. From a browser, take the element's box and pass the device pixel ratio as `--scale`:
  - full-page capture: `const r = el.getBoundingClientRect(); [r.x + scrollX, r.y + scrollY, r.width, r.height]`;
  - viewport capture: the same without `scrollX` and `scrollY`;
  - no page evaluation (mobile, desktop): read the box from the saved original, with `--scale 1`.
- **Label:** what is wrong, with the values (actual vs expected), plus page › component, e.g. `Total 1,234.50 ≠ expected 1,243.50 | /orders/42 › Summary`. Keep it short and developer-friendly.
- **Photos, maps and busy charts** have no empty space for an outline. The tool leaves them untouched and shows the columns and rows of the mark with red bars in the blank edges. Name the exact element in the label.
- **Non-visual defects** (API, database, log, performance): render the relevant request/response, query result, log or waterfall into a page, capture it, and annotate it the same way. Its values stay as recorded, without asterisks (sqa-evidence-integrity §5).
- **Without Pillow:** ask to install it, or do the same with the session's image tool: a larger canvas, the original at 1:1, the label beside it, thin outlines and arrows through empty areas only. Then run `verify ORIGINAL ANNOTATED --origin X,Y` where Pillow exists, or open both files side by side, go through the quality check, and report that the pixel comparison was not run.

**Combined screenshot** (supplementary; the individual pairs always stay):
- **When it is required:** whenever the issue can only be understood by looking at more than one screen or state, for example:
  - expected (reference, design or specification) vs actual;
  - before vs after an action (save, refresh, re-login, switch);
  - role vs role (e.g. admin panel vs vendor panel) for the same record;
  - desktop vs mobile, LTR vs RTL, light vs dark, language A vs B;
  - UI vs API / export / list vs detail;
  - the steps of one reproduction flow;
  - the different states of the same issue.
- If one annotated image already shows the whole issue, do **not** make a combined one.
- **One issue per image:** every panel belongs to the same Issue ID (`combine` enforces this). Never combine unrelated issues.
- **Name:** `<IssueID>_<Module>_<Feature>_Combined_NN.png` in the issue's folder.
- **Content:**
  - built from the **annotated** panels, so the marks and arrows carry over;
  - one caption per panel: label (e.g. `Expected`, `Actual`, `1.`) + role / viewport / theme / language + page;
  - one title line: TC ID, Issue ID, actual vs expected.
- **Layout:** side by side for 2 panels (`row`), stacked for 3+ or wide pages (`column`), in step or comparison order.
- **Readability:** panels stay complete and at 1:1 scale (`combine` checks this pixel by pixel). Keep dimensions consistent by capturing compared states at the same viewport and zoom, unless the viewport is what is being compared.
```bash
D=SQA-Evidence/Issues/BUG-014
python3 $T combine $D/BUG-014_Vendor_Price_Combined_01.png $D/BUG-014_Vendor_Price_Annotated_01.png $D/BUG-014_Vendor_Price_Annotated_02.png \
  --caption "Expected · Admin › /products/12 — price 120.00" --caption "Actual · Vendor › /products/12 — price 100.00 (after refresh)" \
  --title "TC_014 · BUG-014 · Vendor shows 100.00, expected 120.00 after the admin change" --layout row
```

**Verify** every file (the quality check of sqa-evidence-integrity §5):
- it exists, is larger than 0 bytes and starts with the PNG signature;
- the tool printed `ACCEPTED` for it. To repeat the check: `verify ORIGINAL ANNOTATED`, `verify-combined COMBINED PANEL...`;
- **open** the original: it is sharp, complete, readable, unmasked, and shows the bug. The tool cannot judge this for you;
- **open** each annotated and combined image: the mark is on the right element, the label is readable, nothing is hidden, the captions and title are present.

A file that fails is **rejected**: delete the rejected annotated or combined copy and regenerate it from the untouched original under the same name, so the pair keeps its Sequence. When the original itself is defective, recapture it with the next Sequence. Never submit, upload or link a rejected image; if it was already uploaded, upload the new copy and rebuild its Reference link (sqa-drive-upload).

**Hand-off:**
- the annotated and combined files → **sqa-drive-upload** (upload, verified Drive URLs, then the Reference links);
- the issue record → **sqa-issue-tracking**;
- the test-case row → `write_refs`.

The workbooks are written only by the run's **named writer** (hero §8). In a team run, put the filenames and the verified Drive URLs in your report and the writer applies them; working alone, you are the writer.

**Test-case workbook (`write_refs`)** (preserve everything else):
- **Columns** are found by header name, in a header row within the first 15 rows: `Test Case ID`, `Actual Result`, `Execution Status`, `Bug ID`, and the Reference column (`Screenshot Reference`, `Reference`, `Evidence`, `Evidence Link`, `Screenshots`). A missing `Bug ID` or Reference column is appended after the last column (as `Bug ID` / `Screenshot Reference`); columns are never reordered or deleted.
- **Missing row:** the row is found by Test Case ID. If it is missing, it is added at the end with a note in Actual Result, and reported.
- **The Reference cell** holds the issue's **Reference links** from sqa-drive-upload `reference_links`:
  - one per line: the verified Drive URL, else the local file link;
  - the first link is also the cell's hyperlink;
  - never filenames, paths without `file:///`, or text such as "Screenshot attached".
  - A Pass row's Reference cell is cleared.
  - A Fail without evidence is allowed only when capture was technically impossible, or the failure duplicates a known issue (Bug ID = that issue's ID, `no_evidence_reason="duplicate of <ID>"`). The reason goes to the report, never into the cell.
- **Safety:** back up once per run, reopen after saving, and verify the stored values and the hyperlink.
```python
import openpyxl, shutil, re, datetime
from openpyxl.styles import Alignment
# Needs reference_links() and bad_reference_lines() from sqa-drive-upload §5: load that block first.
STATUSES = {"Pass", "Fail", "Blocked", "Not Executed"}
REF_NAMES = ["screenshot reference", "reference", "evidence", "evidence link", "evidence links", "screenshots", "screenshot"]
_backed_up = set()                                         # one backup per workbook per run
_n = lambda v: re.sub(r"[\s_]+", " ", str(v or "")).strip().lower()

def write_refs(xlsx, tc_id, status, actual, bug_id="", files=(), verified_drive=None, no_evidence_reason="", root="SQA-Evidence"):
    """One executed test-case row: status, actual result, Bug ID and Reference links. Returns (row, links, local_fallbacks)."""
    if status not in STATUSES: raise ValueError(f"invalid status {status!r}")
    if status in ("Fail", "Blocked") and not (actual or "").strip(): raise ValueError(f"{tc_id}: {status} needs an actual result / reason")
    links, local = reference_links(bug_id, files, verified_drive, root) if files else ([], [])
    if status == "Fail" and not links and not no_evidence_reason: raise ValueError(f"{tc_id}: Fail needs evidence links, or a no_evidence_reason for the report")
    if xlsx not in _backed_up:
        shutil.copy2(xlsx, f"{xlsx}.bak_{datetime.datetime.now():%Y%m%d_%H%M%S}"); _backed_up.add(xlsx)
    wb = openpyxl.load_workbook(xlsx); ws = hr = None
    for s in wb.worksheets:
        hr = next((r for r in range(1, min(s.max_row, 15) + 1) if any(_n(c.value) == "test case id" for c in s[r])), None)
        if hr: ws = s; break
    if ws is None: raise ValueError("no sheet with a 'Test Case ID' header")
    h = {_n(c.value): c.column for c in ws[hr] if c.value is not None}
    for name in ("actual result", "execution status"):
        if name not in h: raise ValueError(f"required column {name!r} missing")
    ref_col = next((h[n] for n in REF_NAMES if n in h), None)
    for key, title in (("bug id", "Bug ID"), ("ref", "Screenshot Reference")):   # append only, never reorder
        if (key == "ref" and ref_col is None) or (key == "bug id" and key not in h):
            c = ws.max_column + 1; ws.cell(hr, c, title)
            if key == "ref": ref_col = c
            else: h[key] = c
    row = next((r for r in range(hr + 1, ws.max_row + 1) if str(ws.cell(r, h["test case id"]).value).strip() == tc_id), None)
    if row is None:                                        # never silent: append + flag
        row = ws.max_row + 1; ws.cell(row, h["test case id"], tc_id)
        actual = f"[Row added by QA run - {tc_id} was not in the sheet] {actual}"
    ws.cell(row, h["execution status"], status); ws.cell(row, h["actual result"], actual); ws.cell(row, h["bug id"], bug_id or None)
    cell = ws.cell(row, ref_col); cell.value = "\n".join(links) or None; cell.hyperlink = links[0] if links else None
    if links: a = cell.alignment; cell.alignment = Alignment(horizontal=a.horizontal, vertical=a.vertical, wrap_text=True)
    if bad_reference_lines(cell.value): raise ValueError(f"{tc_id}: Reference cell would hold non-links")
    wb.save(xlsx)
    chk = openpyxl.load_workbook(xlsx)[ws.title]           # reopen and verify
    c2 = chk.cell(row, ref_col)
    if (c2.value or "") != "\n".join(links) or chk.cell(row, h["execution status"]).value != status \
       or (links and (c2.hyperlink is None or c2.hyperlink.target != links[0])):
        raise RuntimeError(f"{tc_id}: Excel verification failed after save")
    return row, links, local
```
(openpyxl can drop charts and images inside a workbook. If the workbook contains them, warn and work on a copy.)

**Bug ID** (= Issue ID): the existing ID when the finding duplicates a known issue (no new record and no new screenshots), otherwise the ID from your block (or the next ID in the issue list's own format when working alone).

## 5. Execution Steps
1. Receive the confirmed, non-duplicate defect: TC ID, module, feature, viewport/theme/language/role, actual vs expected, page, component, locator or region.
2. Get the issue ID: your block, `next_id` when alone, or the existing ID for a retest.
3. Generate the filenames per sqa-evidence-naming (`next_name`); nothing is overwritten.
4. Set the viewport and state, reproduce, then capture the original.
5. Annotate a copy of the saved original with `evidence_image.py annotate` (marks, arrows, label). `REJECTED` → fix the marks and run it again.
6. Decide whether a combined image is needed. If yes, capture every panel as its own original + annotated pair, then build and verify the combined image.
7. Verify all files with the quality check (sqa-evidence-integrity §5): `ACCEPTED` by the tool, opened, and visually correct. Reject and regenerate any that fail.
8. Upload the annotated and combined files and verify them (sqa-drive-upload), giving the verified Drive URLs.
9. The named writer records the issue (sqa-issue-tracking) and the test-case row (`write_refs`), with the Reference links, and verifies after saving.
10. Return the issue with its files, links and evidence status (sqa-evidence-integrity §1 step 10).

## 6. Testing Checklist
- [ ] Original (`_Actual_NN`) captured at the relevant viewport, with context; never edited
- [ ] Annotated copy beside it with the same Sequence; marks on the exact element(s); arrow; label with actual vs expected and page › component
- [ ] Nothing blurred, masked, covered, cropped or resized: `ACCEPTED` by `evidence_image.py`, then opened and checked (sqa-evidence-integrity §5)
- [ ] Combined image when the issue spans several screens or states (one issue only, captioned panels, title line), and none when one image is enough
- [ ] Filenames per sqa-evidence-naming; nothing overwritten
- [ ] Files verified on disk
- [ ] Annotated and combined files uploaded and verified, or the upload failure recorded
- [ ] Reference cells hold only verified links (Drive, else local), one per line
- [ ] Duplicates of known issues got no new screenshots
- [ ] Other Excel data untouched

## 7. Expected Results
For every confirmed issue:
- an original and an annotated PNG exist, with convention-compliant, unique names, plus a combined PNG where it is needed;
- the annotated image makes the defect obvious without hiding anything;
- the test-case row's Reference cell holds exactly that issue's verified links, Bug ID is filled, and no other cell changed.

## 8. Pass/Fail Criteria
- **Pass:** every checklist item is true for every confirmed issue in the run.
- **Fail:** any of these:
  - a missing or edited original;
  - a missing annotated file, or an annotation without a mark, arrow or label;
  - any original information blurred, masked, redacted, covered, cropped away or made unreadable (sqa-evidence-integrity §5, zero tolerance);
  - an annotated copy that was not compared with its original, without saying so;
  - an overwritten file;
  - a multi-screen issue without a combined image, or a combined image mixing issues or without captions;
  - a bad filename;
  - a Reference cell holding a filename, text, a non-link path or an unverified URL;
  - other Excel data altered.
- **Blocked:** the defect cannot be reproduced for capture. Record the steps tried; the issue is then "Unconfirmed", not a confirmed bug.

## 9. Required Inputs and Outputs
**Inputs:**
- environment and write authorisation; TC ID; issue ID; module; feature;
- viewport / theme / language / role; actual vs expected; page and component; locator or region;
- the page in the defective state; the workbook path (writer only).

**Outputs:**
- `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png`, `..._Annotated_NN.png`, and `..._Combined_NN.png` when needed
- `artifacts/reports/bug-register.md` row (shared schema, written by the named writer):
  ```
  | Bug ID | TC ID(s) | Module | Feature | Title | Issue type | Severity | Priority | Viewport/Lang/Theme | Description (actual vs expected) | Steps | Original file | Annotated file | Combined file | Reference links | Evidence status | Duplicate of | Reported by agent | Status |
  ```
- Test-case row updated (Execution Status, Actual Result, Bug ID, Reference links)
- Returned to the caller: `{ tcId, issueId, original: [...], annotated: [...], combined: [...], driveUrls: {file: url}, links: [...], evidenceStatus }`
