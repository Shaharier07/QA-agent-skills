---
name: qa-screenshot-annotation
description: Use whenever any agent or skill finds a new confirmed bug, failure or defect, or a retest result needs evidence - automatically, without being asked - capturing the original screen at the relevant viewport, annotating the exact problem area (rectangle, circle, highlight, arrow, label with values) without hiding information, combining related screenshots (expected vs actual, before/after, role vs role, desktop vs mobile, LTR vs RTL, steps) into one image, verifying the files, and writing the issue's Reference links into the test-case workbook. Mandatory for every confirmed issue.
---

# Skill: Screenshot & Annotation (Bug Evidence)

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first. This skill is step 4 of the *Issue Evidence Workflow* (evidence-rules §1).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.

## 1. Skill Name
`qa-screenshot-annotation` — Screenshot & Annotation / Bug Evidence

## 2. Description
Produces the visual evidence for a confirmed defect, all named per **qa-evidence-naming**:
- the untouched **original** (`Actual`);
- an **annotated** copy that pinpoints the problem;
- a **combined** image when one screenshot cannot explain it.

Uploads and links come from **qa-drive-evidence**, the issue record from **qa-issue-management**. This skill writes the test-case workbook rows (`write_refs`).

## 3. Objective
A developer understands the defect from the annotated image alone, and can trace Test Case ID → Issue ID → annotated image → Reference link.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**, whichever agent or skill found it. Evidence is never skipped because it is not the finder's speciality, and never waits for the user to ask.
- Excel: preserve all existing information. Update only Actual Result, Execution Status, Bug ID and the Reference column of the rows you executed. A Reference cell holds **only direct links** (qa-drive-evidence).
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

**When:**
- Every newly confirmed, reportable issue, after it was validated and checked for duplicates (evidence-rules §1 steps 1–2). A duplicate of a known issue gets **no new screenshots**.
- Every retest (`Retest` / `RetestAnnotated`).
- An unconfirmed observation gets no bug evidence.

**Issue ID first:**
- in a team run, the next ID from your block in `artifacts/run-context.md`;
- working alone, `next_id` from qa-issue-management;
- for retests, the existing ID.

**Filenames and folders:** exactly as **qa-evidence-naming** defines (`[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png`, under `SQA-Evidence/Issues/<IssueID>/`, retests under `SQA-Evidence/Retesting/<IssueID>/`). `Actual` is the original. Never overwrite; take the next free Sequence.
```
SQA-Evidence/Issues/BUG-012/BUG-012_Order_TotalMobile390_Actual_01.png
SQA-Evidence/Issues/BUG-012/BUG-012_Order_TotalMobile390_Annotated_01.png
```

**Capture the original** (the page must be in the defective state at that moment):
1. **Viewport:** use the viewport (and theme, language, role) where the issue occurs. A mobile-only defect is captured at the mobile size, and the viewport goes in Feature.
2. **Context:** the problem element must be visible, with enough surroundings to recognise the page (title or header, the form or table it belongs to), and without unrelated areas.
   - Full page for short pages.
   - A viewport shot when a full page would lose the state (open dropdown, modal, toast) or shrink the defect.
   - On very long pages, a viewport shot of the element in context.
3. Save `..._Actual_NN.png` untouched. The original is never edited, cropped or re-saved.

**Annotate a copy** (never the original):
- **Mark the exact area:**
  - a **rectangle** (default);
  - a **circle** for a small detail (icon, badge, single value);
  - a **highlight** (outline + translucent fill) for a text range or region where a frame alone is unclear.
  - Mark every part of a multi-part defect, e.g. two values that disagree.
- **Arrow** from the label to each mark.
- **Label:** what is wrong, with the values (actual vs expected), plus page › component, e.g. `Total 1,234.50 ≠ expected 1,243.50 | /orders/42 › Summary`. Keep it short and developer-friendly.
- **Never hide information:**
  - marks are outlines;
  - the highlight fill is translucent;
  - the label sits outside the marked area (above or below).
  - Open the result. If the label covers anything relevant, move it (`labelPos`) or add an annotated close-up (next Sequence).

Playwright example (no extra libraries). It wraps and clamps the label inside the viewport, and draws several marks for one defect:
```js
async function annotate(page, targets, text, opts = {}) {     // targets: a locator, or an array of locators (parts of ONE defect)
  const { shape = 'rect', labelPos = 'auto' } = opts;          // shape 'rect' | 'circle' | 'highlight'; labelPos 'auto' | 'above' | 'below'
  const boxes = [];
  for (const t of Array.isArray(targets) ? targets : [targets]) {
    await t.scrollIntoViewIfNeeded();
    const b = await t.boundingBox();
    if (!b) throw new Error('annotate: a target element is not visible');
    boxes.push(b);
  }
  await page.evaluate(({ boxes, text, shape, labelPos }) => {
    const sx = scrollX, sy = scrollY, vw = document.documentElement.clientWidth, R = '#E11D48';
    const rs = boxes.map(b => ({ x: b.x + sx - 5, y: b.y + sy - 5, w: b.width + 10, h: b.height + 10 }));
    const top = Math.min(...rs.map(r => r.y)), bottom = Math.max(...rs.map(r => r.y + r.h)), left = Math.min(...rs.map(r => r.x));
    const lw = Math.min(440, vw - 16), tw = Math.min(lw, text.length * 7.6 + 16);   // max and estimated label width
    const lh = Math.ceil((text.length * 7.6) / (lw - 16)) * 18 + 14;          // estimated wrapped height
    const above = labelPos === 'above' || (labelPos === 'auto' && top - sy > lh + 48);
    const ly = above ? top - lh - 40 : bottom + 40;
    const lx = Math.min(Math.max(sx + 8, left), sx + vw - lw - 8);           // keep the label inside the viewport
    const id = 'qa_m' + Math.random().toString(36).slice(2, 8);
    const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const mark = r => shape === 'circle'
      ? `<ellipse cx="${r.x + r.w / 2}" cy="${r.y + r.h / 2}" rx="${r.w / 2 + 6}" ry="${r.h / 2 + 6}" fill="none" stroke="${R}" stroke-width="3"/>`
      : `<rect x="${r.x}" y="${r.y}" width="${r.w}" height="${r.h}" rx="3" stroke="${R}" stroke-width="3" fill="${shape === 'highlight' ? 'rgba(250,204,21,0.28)' : 'none'}"/>`;
    const line = pts => `<polyline points="${pts.map(p => p.join(',')).join(' ')}" fill="none" stroke="${R}" stroke-width="3" marker-end="url(#${id})"/>`;
    const crosses = (x1, y1, x2, y2, self) => rs.some(o => o !== self && Array.from({ length: 41 }, (_, k) => k / 40).some(t => {
      const x = x1 + (x2 - x1) * t, y = y1 + (y2 - y1) * t; return x > o.x - 2 && x < o.x + o.w + 2 && y > o.y - 2 && y < o.y + o.h + 2; }));
    const arrow = (r, i) => {
      const m = Math.min(12, r.w / 2), ay = above ? ly + lh : ly;
      const ax = Math.min(Math.max(r.x + 16, lx + 16), lx + tw - 16);         // starts on the label
      const tx = Math.min(Math.max(r.x + m, ax - 120), r.x + r.w - m), ty = above ? r.y - 3 : r.y + r.h + 3;   // ends on the mark's edge
      if (!crosses(ax, ay, tx, ty, r)) return line([[ax, ay], [tx, ty]]);
      // another mark is in the way: go round all marks and come in from the side, so no arrow covers a marked value
      const right = Math.max(...rs.map(o => o.x + o.w)) + 14 + i * 8, left = Math.min(...rs.map(o => o.x)) - 14 - i * 8;
      const side = right < sx + vw - 4 ? right : left > sx + 4 ? left : null;
      if (side === null) return line([[ax, ay], [tx, ty]]);
      const my = r.y + r.h / 2, ex = side === right ? r.x + r.w + 3 : r.x - 3;
      return line([[Math.min(Math.max(side, lx + 16), lx + tw - 16), ay], [side, ay + (above ? 16 : -16)], [side, my], [ex, my]]);
    };
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    s.setAttribute('class', '__qa_ann');
    s.setAttribute('width', document.documentElement.scrollWidth); s.setAttribute('height', document.documentElement.scrollHeight);
    s.style.cssText = 'position:absolute;left:0;top:0;z-index:2147483647;pointer-events:none;overflow:visible';
    s.innerHTML = `<defs><marker id="${id}" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" refX="12" refY="7" orient="auto"><path d="M0,0L14,7L0,14z" fill="${R}"/></marker></defs>
      ${rs.map(mark).join('')}${rs.map(arrow).join('')}
      <foreignObject x="${lx}" y="${ly}" width="${lw}" height="${lh + 60}" style="overflow:visible"><div xmlns="http://www.w3.org/1999/xhtml" style="display:inline-block;max-width:${lw}px;background:${R};color:#fff;font:bold 13px/18px Arial,sans-serif;padding:7px 8px;border-radius:4px;direction:ltr;word-wrap:break-word">${esc(text)}</div></foreignObject>`;
    document.body.appendChild(s);
  }, { boxes, text, shape, labelPos });
}
const clearAnnotations = page => page.evaluate(() => document.querySelectorAll('.__qa_ann').forEach(e => e.remove()));
// const dir = 'SQA-Evidence/Issues/BUG-012', base = 'BUG-012_Order_TotalMobile390';
// await page.screenshot({ path: `${dir}/${base}_Actual_01.png`, fullPage: true });
// await annotate(page, [page.locator('#total'), page.locator('#lines')], 'Total 1,234.50 ≠ sum of lines 1,243.50 | /orders/42 › Summary', { shape: 'highlight' });
// await page.screenshot({ path: `${dir}/${base}_Annotated_01.png`, fullPage: true });
// await clearAnnotations(page);
```
- If the browser tool cannot inject an overlay, annotate a **copy** of the saved original with an image tool (e.g. Pillow `ImageDraw.rectangle/ellipse/line/text`).
- **Non-visual defects** (API, database, log, performance): render the relevant masked request/response, query result, log or waterfall into a page, and annotate that the same way.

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
- **Readability:** panels stay at 1:1 scale (no stretching or cropping). Keep dimensions consistent by capturing compared states at the same viewport and zoom, unless the viewport is what is being compared.
```js
const fs = require('fs'), path = require('path');
async function combine(page, files, out, captions = [], title = '', layout = 'row') {   // separate page, not the app tab
  const ids = new Set([...files, out].map(f => path.basename(f).split('_')[0]));
  if (ids.size !== 1) throw new Error('combine: all panels and the output must belong to the same issue');
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const img = (f, i) => `<figure style="margin:0"><figcaption style="font:bold 15px Arial;color:#E11D48;padding:6px 0">${esc(captions[i] || '')}</figcaption>
    <img src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}" style="display:block;border:1px solid #999"></figure>`;
  await page.setViewportSize({ width: 800, height: 600 });
  await page.setContent(`<body style="margin:0;background:#fff"><div id="c" style="display:inline-block;padding:16px">
    ${title ? `<div style="font:bold 17px Arial;color:#111;padding-bottom:10px">${esc(title)}</div>` : ''}
    <div style="display:flex;flex-direction:${layout};gap:24px;align-items:flex-start">${files.map(img).join('')}</div></div></body>`);
  await page.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
  await page.locator('#c').screenshot({ path: out });                         // element shot = whole composite at 1:1
}
// await combine(page2, [`${dir}/BUG-014_Vendor_Price_Annotated_01.png`, `${dir}/BUG-014_Vendor_Price_Annotated_02.png`],
//   `${dir}/BUG-014_Vendor_Price_Combined_01.png`,
//   ['Expected · Admin › /products/12 — price 120.00', 'Actual · Vendor › /products/12 — price 100.00 (after refresh)'],
//   'TC_014 · BUG-014 · Vendor shows 100.00, expected 120.00 after the admin change');
```

**Verify** every file:
- it exists, is larger than 0 bytes and starts with the PNG signature;
- **open** each annotated and combined image: the mark is on the right element, the label is readable, nothing relevant is hidden, the captions and title are present.

If not, recapture or rebuild it with the next Sequence.

**Hand-off:**
- the annotated and combined files → **qa-drive-evidence** (upload, verified Drive URLs, then the Reference links);
- the issue record → **qa-issue-management**;
- the test-case row → `write_refs`.

The workbooks are written only by the run's **named writer** (hero §8). In a team run, put the filenames and the verified Drive URLs in your report and the writer applies them; working alone, you are the writer.

**Test-case workbook (`write_refs`)** (preserve everything else):
- **Columns** are found by header name, in a header row within the first 15 rows: `Test Case ID`, `Actual Result`, `Execution Status`, `Bug ID`, and the Reference column (`Screenshot Reference`, `Reference`, `Evidence`, `Evidence Link`, `Screenshots`). A missing `Bug ID` or Reference column is appended after the last column (as `Bug ID` / `Screenshot Reference`); columns are never reordered or deleted.
- **Missing row:** the row is found by Test Case ID. If it is missing, it is added at the end with a note in Actual Result, and reported.
- **The Reference cell** holds the issue's **Reference links** from qa-drive-evidence `reference_links`:
  - one per line: the verified Drive URL, else the local file link;
  - the first link is also the cell's hyperlink;
  - never filenames, paths without `file:///`, or text such as "Screenshot attached".
  - A Pass row's Reference cell is cleared.
  - A Fail without evidence is allowed only when capture was technically impossible, or the failure duplicates a known issue (Bug ID = that issue's ID, `no_evidence_reason="duplicate of <ID>"`). The reason goes to the report, never into the cell.
- **Safety:** back up once per run, reopen after saving, and verify the stored values and the hyperlink.
```python
import openpyxl, shutil, re, datetime
from openpyxl.styles import Alignment
# Needs reference_links() and bad_reference_lines() from qa-drive-evidence §5: load that block first.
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
3. Generate the filenames per qa-evidence-naming (`next_name`); nothing is overwritten.
4. Set the viewport and state, reproduce, then capture the original.
5. Annotate (marks, arrows, label), capture the annotated copy, and clear the overlay.
6. Decide whether a combined image is needed. If yes, capture every panel as its own original + annotated pair, then build and verify the combined image.
7. Verify all files: they exist, are PNG and are visually correct.
8. Upload the annotated and combined files and verify them (qa-drive-evidence), giving the verified Drive URLs.
9. The named writer records the issue (qa-issue-management) and the test-case row (`write_refs`), with the Reference links, and verifies after saving.
10. Return the issue with its files, links and evidence status (evidence-rules §1 step 10).

## 6. Testing Checklist
- [ ] Original (`_Actual_NN`) captured at the relevant viewport, with context; never edited
- [ ] Annotated copy beside it with the same Sequence; marks on the exact element(s); arrow; label with actual vs expected and page › component
- [ ] Annotation hides nothing relevant (opened and checked)
- [ ] Combined image when the issue spans several screens or states (one issue only, captioned panels, title line), and none when one image is enough
- [ ] Filenames per qa-evidence-naming; nothing overwritten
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
  - a label covering the defect;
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
