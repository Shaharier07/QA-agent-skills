---
name: qa-screenshot-annotation
description: Use whenever a bug, failure, defect or retest result needs screenshot evidence - capturing the actual screen, annotating the exact problem area (rectangle, arrow, circle, label), combining several screenshots into one image, verifying the files, and writing exact filenames into the test-case Excel Screenshot Reference column. Mandatory for every confirmed issue.
---

# Skill: Screenshot & Annotation (Bug Evidence)

## 1. Skill Name
`qa-screenshot-annotation` — Screenshot & Annotation / Bug Evidence

## 2. Description
Produces traceable visual evidence for a defect: an untouched actual screenshot, an annotated copy that pinpoints the issue, and a combined image when several screenshots explain it better. Filenames and folders follow **qa-evidence-naming**; the issue ID comes from **qa-issue-management**; annotated images go to Drive via **qa-drive-evidence**. It records the exact filename(s) in the Excel test case row.

## 3. Objective
Every reported issue is backed by verifiable evidence that any reader can trace from Test Case ID → Issue ID → screenshot file → Drive URL.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every issue has evidence: actual + annotated screenshot via **qa-screenshot-annotation**, named per **qa-evidence-naming**, after a duplicate check in **qa-issue-management**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite), and write the exact filename(s) into Excel. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

**Issue ID first**: before capturing, get the issue ID from **qa-issue-management** (the existing ID when the finding duplicates a known issue, otherwise the next new ID).

**Filenames and folders**: exactly as **qa-evidence-naming** defines (`[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png` under `SQA-Evidence/Issues/<IssueID>/`, retests under `SQA-Evidence/Retesting/<IssueID>/`). Example pair:
```
SQA-Evidence/Issues/BUG-012/BUG-012_Order_TotalDesktop_Actual_01.png
SQA-Evidence/Issues/BUG-012/BUG-012_Order_TotalDesktop_Annotated_01.png
```
- The annotated file uses the same Sequence as the actual file it marks. During retest use `Retest` / `RetestAnnotated`.
- **Never overwrite.** If a name exists, take the next free Sequence.

**Capture** (the page must be in the defective state at that moment):
1. Scroll the target element into view. Take the **actual** screenshot (full page, or viewport if full page hides the state, e.g. an open dropdown) → `..._Actual_NN.png`.
2. Add an annotation overlay, take the **annotated** screenshot → `..._Annotated_NN.png`, then remove the overlay. The overlay must contain:
   - a **red rectangle** (≥ 3 px, #E11D48) around the exact element(s) at fault, or a **red circle** (`shape = 'circle'`) for a small detail such as an icon, badge or single value;
   - a **red arrow** from the label to the rectangle;
   - a **short description** (what is wrong, with measured values, e.g. `VAT UI 8.09 ≠ expected 8.10`);
   - the **page and component** (e.g. `/orders/new › Order summary`).

   Playwright example (no extra libraries needed). The label is clamped inside the viewport, wraps long text, and sits clear of the target:
   ```js
   async function annotate(page, locator, text, shape = 'rect') {  // text = "description | page › component"; shape 'rect' | 'circle'
     await locator.scrollIntoViewIfNeeded();
     const b = await locator.boundingBox();
     if (!b) throw new Error('annotate: target element is not visible');
     await page.evaluate(({ b, text, shape }) => {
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
         ${shape === 'circle'
           ? `<ellipse cx="${x + w / 2}" cy="${y + h / 2}" rx="${w / 2 + 6}" ry="${h / 2 + 6}" fill="none" stroke="#E11D48" stroke-width="4"/>`
           : `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="#E11D48" stroke-width="4" rx="3"/>`}
         <line x1="${ax}" y1="${above ? ly + lh : ly}" x2="${tx}" y2="${above ? y - 3 : y + h + 3}" stroke="#E11D48" stroke-width="3" marker-end="url(#qa_m)"/>
         <foreignObject x="${lx}" y="${ly}" width="${lw}" height="${lh + 60}" style="overflow:visible"><div xmlns="http://www.w3.org/1999/xhtml" style="display:inline-block;max-width:${lw}px;background:#E11D48;color:#fff;font:bold 13px/18px Arial,sans-serif;padding:7px 8px;border-radius:4px;direction:ltr;word-wrap:break-word">${esc(text)}</div></foreignObject>`;
       document.body.appendChild(s);
     }, { b, text, shape });
   }
   // const dir = 'SQA-Evidence/Issues/BUG-012', base = 'BUG-012_Order_TotalDesktop';
   // await page.screenshot({ path: `${dir}/${base}_Actual_01.png`, fullPage: true });
   // await annotate(page, page.locator('#vat'), 'VAT UI 6.82 ≠ expected 6.83 | /orders/new › Order summary');
   // await page.screenshot({ path: `${dir}/${base}_Annotated_01.png`, fullPage: true });
   // await page.evaluate(() => document.getElementById('__qa_ann')?.remove());
   ```
   Always open the annotated image and confirm the box surrounds the right element and the full label is readable. If the label covers relevant content, move it (or crop a second annotated close-up named with the `_NN` suffix).
   If the browser tool cannot inject an overlay, annotate a copy of the saved actual file with an image tool (e.g. Pillow `ImageDraw.rectangle/ellipse/line/text`). Never annotate the actual file itself.
3. For non-visual defects (API, calculation from an API, console error), render the relevant request/response or log (with secrets masked) into a page or the app's state, and annotate that.
4. **Combine** when one image cannot show the whole bug: see *Combined screenshot* below.
5. **Verify** that every file exists, is larger than 0 bytes and opens as PNG. Visually check that the annotated image shows the marking on the right element. If not, recapture.
6. Hand the annotated and combined files to **qa-drive-evidence** for upload, and the filenames plus URLs to **qa-issue-management** for the issue list.

**Combined screenshot** (in addition to the individual pairs, when one screenshot cannot show the whole bug):
- **When it is required**: whenever the bug can only be understood by looking at more than one screen or state, for example:
  - a multi-step flow (the bug appears only after step A → B → C);
  - before vs after an action (save, refresh, re-login, language/theme switch);
  - Admin vs Vendor (or two roles) showing different data for the same record;
  - UI vs API / UI vs export / list vs detail page showing different values;
  - the same page at different viewports, themes or languages (works on one, broken on another);
  - an expected (reference/design) state vs the actual state.
  If a single annotated screenshot already shows the whole bug, do **not** make a combined one.
- **Name and folder**: per **qa-evidence-naming**, `<IssueID>_<Module>_<Feature>_Combined_NN.png` in the same `SQA-Evidence/Issues/<IssueID>/` folder (e.g. `BUG-014_Vendor_StaleData_Combined_01.png`). Never overwrite; take the next Sequence.
- **Content**:
  - Build it from the **annotated** screenshots of each panel. Each panel keeps its own actual + annotated pair; the combined image never replaces them, and the panel files are never edited.
  - Panels side by side (2 panels, `layout = 'row'`) or top-to-bottom (3+ panels or wide pages, `layout = 'column'`), in the order of the steps or the comparison.
  - Every panel gets a caption: step number or label + role/viewport/theme/language + page (e.g. `1. Admin › /products/12 — price 120.00`, `2. Vendor › /products/12 — price 100.00 (after refresh)`).
  - One title line on top: TC ID, Issue ID and a one-line summary (actual vs expected).
  - Panels stay at original size (1:1, no stretching or cropping), so text stays as readable as in the source.
- **Build** with Playwright, no extra libraries, on a separate page (`context.newPage()`), not the application tab:
  ```js
  const fs = require('fs');
  async function combine(page, files, out, captions = [], title = '', layout = 'row') {   // layout 'row' (side by side) | 'column' (stacked)
    const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const img = (f, i) => `<figure style="margin:0"><figcaption style="font:bold 15px Arial;color:#E11D48;padding:6px 0">${esc(captions[i] || '')}</figcaption>
      <img src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}" style="display:block;border:1px solid #999"></figure>`;
    await page.setViewportSize({ width: 800, height: 600 });
    await page.setContent(`<body style="margin:0;background:#fff"><div id="c" style="display:inline-block;padding:16px">
      ${title ? `<div style="font:bold 17px Arial;color:#111;padding-bottom:10px">${esc(title)}</div>` : ''}
      <div style="display:flex;flex-direction:${layout};gap:24px;align-items:flex-start">${files.map(img).join('')}</div></div></body>`);
    await page.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
    await page.locator('#c').screenshot({ path: out });                       // element shot = whole composite at 1:1 scale
  }
  // await combine(page, [`${dir}/BUG-014_Vendor_StaleData_Annotated_01.png`, `${dir}/BUG-014_Vendor_StaleData_Annotated_02.png`],
  //   `${dir}/BUG-014_Vendor_StaleData_Combined_01.png`,
  //   ['1. Admin › /products/12 — price 120.00', '2. Vendor › /products/12 — price 100.00 (after refresh)'],
  //   'TC_014 · BUG-014 · Vendor shows 100.00, expected 120.00 after Admin change');
  ```
- **Verify**: the file exists, is > 0 bytes, opens as PNG, and every panel, caption, title and red annotation is readable (open it). If not, rebuild it.
- **Excel**: list the combined filename in **Screenshot Reference** after the annotated filenames, separated by `; ` (e.g. `BUG-014_Vendor_StaleData_Annotated_01.png; BUG-014_Vendor_StaleData_Annotated_02.png; BUG-014_Vendor_StaleData_Combined_01.png`). `write_refs` below validates combined names too.

**Excel update** (preserve everything else):
- Find the columns **by header name** (`Test Case ID`, `Actual Result`, `Execution Status`, `Bug ID`, `Screenshot Reference`). Don't assume column letters. If `Screenshot Reference` or `Bug ID` is missing, append it after the last column; never reorder or delete columns.
- Find the row by Test Case ID. If the row is missing, do not invent one silently: add it at the end, marked with a note in Actual Result, and report it.
- Write the **exact filenames with extension** of the annotated and combined images (each annotated file's actual pair stays on disk beside it). For multiple images, separate them with `; `. No paths. Never write generic text ("Screenshot attached", "see image", "N/A").
- Before saving, every filename in the cell must exist on disk, and every annotated file must have its actual pair. Make a backup copy of the workbook before the first write of a run. Close/reopen the file afterwards to confirm the value was saved.
- Python example (validates, backs up once per run, finds the right sheet, appends a missing row with a note, and re-opens the file to verify):
  ```python
  import openpyxl, shutil, os, re, datetime
  NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*_[A-Za-z0-9]+_[A-Za-z0-9]+_"
                       r"(Actual|Annotated|Combined|Retest|RetestAnnotated)_\d{2,}\.png")   # qa-evidence-naming
  PAIR = {"Annotated": "Actual", "RetestAnnotated": "Retest"}
  STATUSES = {"Pass", "Fail", "Blocked", "Not Executed"}
  _backed_up = set()                                   # one backup per workbook per run

  def write_refs(xlsx, tc_id, status, actual, bug_id, files, shots_root="SQA-Evidence"):
      if status not in STATUSES: raise ValueError(f"invalid status {status!r}")
      if status == "Fail" and not files: raise ValueError(f"{tc_id}: Fail needs at least one screenshot")
      if status in ("Fail", "Blocked") and not (actual or "").strip(): raise ValueError(f"{tc_id}: {status} needs an actual result / reason")
      for f in files:
          m = NAME_RE.fullmatch(f)
          if not m: raise ValueError(f"bad screenshot name {f!r} (generic text is not allowed)")
          folder = os.path.join(shots_root, "Retesting" if m.group(1).startswith("Retest") else "Issues", f.split("_", 1)[0])
          need = [f] + ([f.replace(f"_{m.group(1)}_", f"_{PAIR[m.group(1)]}_")] if m.group(1) in PAIR else [])
          for n in need:
              if not os.path.isfile(os.path.join(folder, n)): raise FileNotFoundError(f"{folder}/{n} missing")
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

**Bug ID** (= Issue ID): always from **qa-issue-management**: the existing ID when the finding duplicates a known issue (no new record), otherwise the next ID in the issue list's own format.

## 5. Execution Steps
1. Receive the defect details: TC ID, module, feature, viewport, description, page, component, locator/region.
2. Get the issue ID from qa-issue-management (duplicate → existing ID).
3. Generate the filenames per qa-evidence-naming and check for uniqueness.
4. Reproduce/hold the defective state → actual screenshot.
5. Overlay → annotated screenshot → remove the overlay.
6. Decide whether the bug needs a **combined screenshot** (multi-step, before/after, role vs role, UI vs API, viewport/theme/language comparison). If yes, capture every panel as its own actual + annotated pair, then build and verify the combined image.
7. Verify the files (exist, non-empty, PNG, visually correct).
8. Upload annotated/combined files via qa-drive-evidence; update the issue list via qa-issue-management; append to the bug register.
9. Update the test-case Excel row; reopen and verify the stored values.

## 6. Testing Checklist
- [ ] Actual screenshot saved under `SQA-Evidence/` (`_Actual_NN`)
- [ ] Annotated screenshot saved beside it with the same Sequence (`_Annotated_NN`); actual file untouched
- [ ] Red rectangle (or circle for a small detail) on the exact element
- [ ] Arrow pointing to the issue
- [ ] Short description with actual vs expected
- [ ] Page and component stated
- [ ] Filename follows the convention and is unique; nothing overwritten
- [ ] Both files verified on disk
- [ ] Combined screenshot created when the bug spans more than one screen/state (panels captioned, title line with TC ID + Issue ID, `_Combined_NN` filename), and not created when one screenshot is enough
- [ ] Issue ID from qa-issue-management (duplicates reuse the existing ID)
- [ ] Annotated/combined files handed to qa-drive-evidence
- [ ] Excel Screenshot Reference contains the exact filename(s) with `.png`
- [ ] No generic references; other Excel data untouched

## 7. Expected Results
For every defect, an actual and an annotated PNG exist with convention-compliant, unique names (plus a combined PNG where useful). The annotated one clearly marks the issue. The Excel row's Screenshot Reference lists exactly those filenames, Bug ID is filled, and no other cell changed.

## 8. Pass/Fail Criteria
- **Pass**: all checklist items are true for every defect in the run.
- **Fail**: any of these:
  - a missing actual or annotated file, or an edited actual file
  - a missing rectangle/circle, arrow, description or page/component on the annotation
  - an overwritten file
  - a multi-screen bug (see *Combined screenshot*) without a combined image, or a combined image with unreadable/uncaptioned panels
  - a filename not matching the convention
  - Excel holding a generic or wrong reference, or a filename that doesn't exist on disk
  - other Excel data altered
- **Blocked**: the defect cannot be reproduced to capture it (record the steps tried; the issue must then be reported as "Unconfirmed", not as a confirmed bug).

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; TC ID; issue ID (from qa-issue-management); module; feature; viewport; short description (actual vs expected); page and component; locator or region of the issue; browser page in the defective state; Excel path.

**Outputs**:
- `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png`, `..._Annotated_NN.png`, and `..._Combined_NN.png` when a combined screenshot is needed
- `artifacts/reports/bug-register.md` row (shared schema, also used by bug-reporting-agent): | Bug ID | TC ID(s) | Module | Issue type | Severity | Viewport/Lang/Theme | Description (actual vs expected) | Steps | Original file | Annotated file | Combined file | Drive URL | Duplicate of | Reported by agent | Status |
- Excel row updated (Execution Status, Actual Result, Bug ID, Screenshot Reference)
- Returned to the caller: `{ tcId, issueId, actual: [...], annotated: [...], combined: [...], excelUpdated: true }`
