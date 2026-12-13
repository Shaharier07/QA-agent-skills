---
name: qa-screenshot-annotation
description: MANDATORY for every detected issue - capture the original screenshot, create an annotated copy (red rectangle around the exact issue, arrow, short description, page/component), save both locally with a unique TC_ID_Module_IssueType_Viewport_YYYYMMDD.png filename, add a combined screenshot (captioned panels side by side / in sequence) when the bug spans several screens or states, verify the files exist, and write the exact filename(s) into the Excel Screenshot Reference column. Use whenever a bug, failure or defect needs evidence.
---

# Skill: Screenshot & Annotation (Bug Evidence)

## 1. Skill Name
`qa-screenshot-annotation` — Screenshot & Annotation / Bug Evidence

## 2. Description
Produces traceable visual evidence for a defect: an untouched original screenshot plus an annotated copy that pinpoints the issue. It saves both with a deterministic, unique filename and records the exact filename(s) in the Excel test case row.

## 3. Objective
Every reported issue is backed by verifiable evidence that any reader can trace from Test Case ID → Bug ID → screenshot file.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every issue has evidence: original + annotated screenshot via **qa-screenshot-annotation**. If that skill is unavailable, save the untouched screenshot to `artifacts/screenshots/original/` and an annotated copy (red rectangle, arrow, short description, page/component) to `artifacts/screenshots/annotated/`, both named `TC_ID_Module_IssueType_Viewport_YYYYMMDD.png` (suffix `_02`, `_03`… instead of overwriting), and write the exact filename(s) into Excel.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

**Folders** (create them if missing; relative to the project root):
```
artifacts/screenshots/original/
artifacts/screenshots/annotated/
artifacts/screenshots/combined/      # only when a combined screenshot is needed (see below)
```
**Filename**: `TC_ID_Module_IssueType_Viewport_YYYYMMDD.png`
- `TC_ID` exactly as in Excel (e.g. `TC_001`). Module and IssueType are each ONE PascalCase segment with no spaces, underscores or special characters (e.g. `Order`, `AmountMismatch`). Viewport token: `Mobile375`, `Mobile390`, `Tablet`, `Laptop`, `Desktop`. Date of capture.
- Example: `TC_001_Order_AmountMismatch_Desktop_20261208.png`
- Validation regex (use everywhere): `^TC_\d{3,}_[A-Za-z0-9]+_[A-Za-z0-9]+_(Mobile375|Mobile390|Tablet|Laptop|Desktop)_\d{8}(_\d{2})?\.png$`. If the project's Excel uses a different TC ID scheme, adapt only the `TC_\d{3,}` part and say so in the report.
- The **same filename** is used in `original/` and `annotated/`.
- **Never overwrite.** If the name exists in either folder, append `_02`, `_03`, … (`TC_001_Order_AmountMismatch_Desktop_20261208_02.png`).

**Capture** (the page must be in the defective state at that moment):
1. Scroll the target element into view. Take the **original** screenshot (full page, or viewport if full page hides the state, e.g. an open dropdown) → `original/<name>`.
2. Add an annotation overlay, take the **annotated** screenshot → `annotated/<name>`, then remove the overlay. The overlay must contain:
   - a **red rectangle** (≥ 3 px, #E11D48) around the exact element(s) at fault;
   - a **red arrow** from the label to the rectangle;
   - a **short description** (what is wrong, with measured values, e.g. `VAT UI 8.09 ≠ expected 8.10`);
   - the **page and component** (e.g. `/orders/new › Order summary`).

   Playwright example (no extra libraries needed). The label is clamped inside the viewport, wraps long text, and sits clear of the target:
   ```js
   async function annotate(page, locator, text) {          // text = "description | page › component"
     await locator.scrollIntoViewIfNeeded();
     const b = await locator.boundingBox();
     if (!b) throw new Error('annotate: target element is not visible');
     await page.evaluate(({ b, text }) => {
       const sx = scrollX, sy = scrollY, vw = document.documentElement.clientWidth;
       const x = b.x + sx - 6, y = b.y + sy - 6, w = b.width + 12, h = b.height + 12;
       const lw = Math.min(440, vw - 16);                                   // label width
       const lh = Math.ceil((text.length * 7.6) / (lw - 16)) * 18 + 14;     // estimated wrapped height
       const above = b.y > lh + 48;                                         // room above the target?
       const ly = above ? y - lh - 40 : y + h + 40;
       const lx = Math.min(Math.max(sx + 8, x), sx + vw - lw - 8);          // keep label inside viewport
       const ax = Math.min(Math.max(x + 16, lx + 16), lx + lw - 16);        // arrow starts on the label
       const tx = Math.min(Math.max(x + 12, ax - 120), x + w - 12);         // arrow ends on the box edge
       const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
       const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
       s.id = '__qa_ann';
       s.setAttribute('width', document.documentElement.scrollWidth); s.setAttribute('height', document.documentElement.scrollHeight);
       s.style.cssText = 'position:absolute;left:0;top:0;z-index:2147483647;pointer-events:none;overflow:visible';
       s.innerHTML = `<defs><marker id="qa_m" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" refX="12" refY="7" orient="auto"><path d="M0,0L14,7L0,14z" fill="#E11D48"/></marker></defs>
         <rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="#E11D48" stroke-width="4" rx="3"/>
         <line x1="${ax}" y1="${above ? ly + lh : ly}" x2="${tx}" y2="${above ? y - 3 : y + h + 3}" stroke="#E11D48" stroke-width="3" marker-end="url(#qa_m)"/>
         <foreignObject x="${lx}" y="${ly}" width="${lw}" height="${lh + 60}" style="overflow:visible"><div xmlns="http://www.w3.org/1999/xhtml" style="display:inline-block;max-width:${lw}px;background:#E11D48;color:#fff;font:bold 13px/18px Arial,sans-serif;padding:7px 8px;border-radius:4px;direction:ltr;word-wrap:break-word">${esc(text)}</div></foreignObject>`;
       document.body.appendChild(s);
     }, { b, text });
   }
   // await page.screenshot({ path: `artifacts/screenshots/original/${name}`, fullPage: true });
   // await annotate(page, page.locator('#vat'), 'VAT UI 6.82 ≠ expected 6.83 | /orders/new › Order summary');
   // await page.screenshot({ path: `artifacts/screenshots/annotated/${name}`, fullPage: true });
   // await page.evaluate(() => document.getElementById('__qa_ann')?.remove());
   ```
   Always open the annotated image and confirm the box surrounds the right element and the full label is readable. If the label covers relevant content, move it (or crop a second annotated close-up named with the `_NN` suffix).
   If the browser tool cannot inject an overlay, annotate the saved original with an image tool (e.g. Pillow `ImageDraw.rectangle/line/text`). Never annotate the original file itself.
3. For non-visual defects (API, calculation from an API, console error), render the relevant request/response or log (with secrets masked) into a page or the app's state, and annotate that.
4. **Verify** that both files exist, are larger than 0 bytes and open as PNG. Visually check that the annotated image shows the box on the right element. If not, recapture.

**Combined screenshot** (in addition to the individual pair, when one screenshot cannot show the whole bug):
- **When it is required** — create one whenever the bug can only be understood by looking at more than one screen or state, for example:
  - a multi-step flow (the bug appears only after step A → B → C);
  - before vs after an action (save, refresh, re-login, language/theme switch);
  - Admin vs Vendor (or two roles) showing different data for the same record;
  - UI vs API / UI vs export / list vs detail page showing different values;
  - the same page at different viewports, themes or languages (works on one, broken on another);
  - an expected (reference/design) state vs the actual state.
  If a single annotated screenshot already shows the whole bug, do **not** make a combined one.
- **Folder**: `artifacts/screenshots/combined/` (create it if missing).
- **Filename**: `TC_ID_Module_IssueType_Combined_YYYYMMDD.png` — same rules as above, with `Combined` in place of the viewport token (e.g. `TC_014_Vendor_StaleData_Combined_20261208.png`). Regex: `^TC_\d{3,}_[A-Za-z0-9]+_[A-Za-z0-9]+_Combined_\d{8}(_\d{2})?\.png$`. Never overwrite; use `_02`, `_03`….
- **Content**:
  - Build it from the **annotated** screenshots of each panel (each panel still has its own original + annotated pair saved as usual — the combined image never replaces them).
  - Arrange the panels side by side (2 panels) or in a grid / top-to-bottom sequence (3+ panels), in the order of the steps or the comparison.
  - Every panel gets a caption: step number or label + role/viewport/theme/language + page (e.g. `1. Admin › /products/12 — price 120.00`, `2. Vendor › /products/12 — price 100.00 (after refresh)`).
  - Add one title line on top: TC ID, Bug ID and a one-line summary of the bug (actual vs expected).
  - Keep the panels at readable size (scale them equally; do not shrink text until it is unreadable). Use any available image tool; the panel images themselves must not be edited.
- **Verify**: the file exists, is > 0 bytes, opens as PNG, and every panel, caption and red annotation is readable. If not, rebuild it.
- **Excel**: add the combined filename to **Screenshot Reference** after the individual filenames, separated by `; ` (e.g. `TC_014_Vendor_StaleData_Desktop_20261208.png; TC_014_Vendor_StaleData_Desktop_20261208_02.png; TC_014_Vendor_StaleData_Combined_20261208.png`). The combined file is checked in `combined/` only, not in `original/` / `annotated/` — the example `write_refs` below validates individual pairs only, so check combined names separately against the regex above and the `combined/` folder.

**Excel update** (preserve everything else):
- Find the columns **by header name** (`Test Case ID`, `Actual Result`, `Execution Status`, `Bug ID`, `Screenshot Reference`). Don't assume column letters. If `Screenshot Reference` or `Bug ID` is missing, append it after the last column; never reorder or delete columns.
- Find the row by Test Case ID. If the row is missing, do not invent one silently: add it at the end, marked with a note in Actual Result, and report it.
- Write the **exact filenames with extension**. For multiple images, separate them with `; ` (or newlines). No paths. Never write generic text ("Screenshot attached", "see image", "N/A").
- Before saving, every filename in the cell must exist in both folders. Make a backup copy of the workbook before the first write of a run. Close/reopen the file afterwards to confirm the value was saved.
- Python example (validates, backs up once per run, finds the right sheet, appends a missing row with a note, and re-opens the file to verify):
  ```python
  import openpyxl, shutil, os, re, datetime
  VIEWPORTS = "Mobile375|Mobile390|Tablet|Laptop|Desktop"
  NAME_RE = re.compile(rf"TC_\d{{3,}}_[A-Za-z0-9]+_[A-Za-z0-9]+_(?:{VIEWPORTS})_\d{{8}}(?:_\d{{2}})?\.png")
  STATUSES = {"Pass", "Fail", "Blocked", "Not Executed"}
  _backed_up = set()                                   # one backup per workbook per run

  def write_refs(xlsx, tc_id, status, actual, bug_id, files, shots_root="artifacts/screenshots"):
      if status not in STATUSES: raise ValueError(f"invalid status {status!r}")
      if status == "Fail" and not files: raise ValueError(f"{tc_id}: Fail needs at least one screenshot")
      if status in ("Fail", "Blocked") and not (actual or "").strip(): raise ValueError(f"{tc_id}: {status} needs an actual result / reason")
      for f in files:
          if not NAME_RE.fullmatch(f): raise ValueError(f"bad screenshot name {f!r} (generic text is not allowed)")
          for d in ("original", "annotated"):
              if not os.path.isfile(os.path.join(shots_root, d, f)): raise FileNotFoundError(f"{d}/{f} missing")
      if xlsx not in _backed_up:
          shutil.copy2(xlsx, f"{xlsx}.bak_{datetime.datetime.now():%Y%m%d_%H%M%S}"); _backed_up.add(xlsx)
      wb = openpyxl.load_workbook(xlsx)
      ws = next((s for s in wb.worksheets if any(str(c.value).strip() == "Test Case ID" for c in s[1] if c.value)), None)
      if ws is None: raise ValueError("no sheet with a 'Test Case ID' header in row 1")
      h = {str(c.value).strip(): c.column for c in ws[1] if c.value}
      for name in ("Actual Result", "Execution Status"):
          if name not in h: raise ValueError(f"required column {name!r} missing")
      for name in ("Bug ID", "Screenshot Reference"):          # append only, never reorder
          if name not in h: h[name] = ws.max_column + 1; ws.cell(1, h[name], name)
      row = next((r for r in range(2, ws.max_row + 1) if str(ws.cell(r, h["Test Case ID"]).value).strip() == tc_id), None)
      if row is None:                                       # never silent: append + flag
          row = ws.max_row + 1; ws.cell(row, h["Test Case ID"], tc_id)
          actual = f"[Row added by QA run - {tc_id} was not in the sheet] {actual}"
      ref = "; ".join(files)
      ws.cell(row, h["Execution Status"], status); ws.cell(row, h["Actual Result"], actual)
      ws.cell(row, h["Bug ID"], bug_id); ws.cell(row, h["Screenshot Reference"], ref)
      wb.save(xlsx)
      chk = openpyxl.load_workbook(xlsx)[ws.title]             # re-open and verify
      if (chk.cell(row, h["Screenshot Reference"]).value or "") != ref or chk.cell(row, h["Execution Status"]).value != status:
          raise RuntimeError(f"{tc_id}: Excel verification failed after save")
      return row
  ```
  (openpyxl can drop charts/images inside a workbook. If the workbook contains them, warn and work on a copy.)

**Bug ID**: use the project's tracker ID if one exists; otherwise `BUG-YYYYMMDD-NNN`, unique per run. If the same issue (same TC + issue type + element) is already reported, reuse that Bug ID and mark the new occurrence as a duplicate instead of creating a new bug.

## 5. Execution Steps
1. Receive the defect details: TC ID, module, issue type, viewport, description, page, component, locator/region.
2. Generate the filename and check for uniqueness.
3. Reproduce/hold the defective state → original screenshot.
4. Overlay → annotated screenshot → remove the overlay.
5. Verify the files (exist, non-empty, PNG, visually correct).
5a. Decide whether the bug needs a **combined screenshot** (multi-step, before/after, role vs role, UI vs API, viewport/theme/language comparison). If yes, capture every panel as its own pair, then build and verify the combined image in `combined/`.
6. Assign or reuse the Bug ID; append it to the bug register.
7. Update the Excel row; reopen and verify the stored values.

## 6. Testing Checklist
- [ ] Original screenshot saved in `original/`
- [ ] Annotated screenshot saved in `annotated/` with the same name
- [ ] Red rectangle on the exact element
- [ ] Arrow pointing to the issue
- [ ] Short description with actual vs expected
- [ ] Page and component stated
- [ ] Filename follows the convention and is unique; nothing overwritten
- [ ] Both files verified on disk
- [ ] Combined screenshot created when the bug spans more than one screen/state (panels captioned, title with TC ID + Bug ID, saved in `combined/`, `_Combined_` filename) — and not created when one screenshot is enough
- [ ] Bug ID assigned or reused (duplicates linked)
- [ ] Excel Screenshot Reference contains the exact filename(s) with `.png`
- [ ] No generic references; other Excel data untouched

## 7. Expected Results
For every defect, two PNG files exist with an identical, convention-compliant, unique name. The annotated one clearly marks the issue. The Excel row's Screenshot Reference lists exactly those filenames, Bug ID is filled, and no other cell changed.

## 8. Pass/Fail Criteria
- **Pass**: all checklist items are true for every defect in the run.
- **Fail**: any of these:
  - a missing original or annotated file
  - a missing rectangle, arrow, description or page/component on the annotation
  - an overwritten file
  - a multi-screen bug (see *Combined screenshot*) without a combined image, or a combined image with unreadable/uncaptioned panels
  - a filename not matching the convention
  - Excel holding a generic or wrong reference, or a filename that doesn't exist on disk
  - other Excel data altered
- **Blocked**: the defect cannot be reproduced to capture it (record the steps tried; the issue must then be reported as "Unconfirmed", not as a confirmed bug).

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; TC ID; module; issue type; viewport; short description (actual vs expected); page and component; locator or region of the issue; browser page in the defective state; Excel path; existing Bug ID (optional).

**Outputs**:
- `artifacts/screenshots/original/<name>.png` and `artifacts/screenshots/annotated/<name>.png`
- `artifacts/screenshots/combined/<TC_ID>_<Module>_<IssueType>_Combined_<YYYYMMDD>.png` when a combined screenshot is needed
- `artifacts/reports/bug-register.md` row (shared schema, also used by bug-reporting-agent): | Bug ID | TC ID(s) | Module | Issue type | Severity | Viewport/Lang/Theme | Description (actual vs expected) | Steps | Original file | Annotated file | Combined file | Duplicate of | Reported by agent | Status |
- Excel row updated (Execution Status, Actual Result, Bug ID, Screenshot Reference)
- Returned to the caller: `{ tcId, bugId, files: [...], combinedFile: <name or null>, excelUpdated: true }`
