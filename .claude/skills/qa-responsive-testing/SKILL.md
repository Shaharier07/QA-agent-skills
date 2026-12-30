---
name: qa-responsive-testing
description: Use when checking layouts across screen sizes - every page at the project's supported viewports (defaults when none are defined - mobile 375x812 and 390x844, tablet 768x1024, laptop 1366x768, desktop 1920x1080) - layout, navigation/sidebar/hamburger, tables and horizontal scrolling, forms, buttons, modals, dropdowns, text wrapping, image scaling, touch interactions and overflow. Use for responsive / cross-device QA.
---

# Skill: Responsive Testing

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `evidence-rules §5`.

## 1. Skill Name
`qa-responsive-testing` — Responsive & Cross-Device Testing

## 2. Description
Loads each page at five standard viewports, measures overflow and overlap programmatically, exercises the navigation and interactive components with touch emulation on mobile/tablet, and reviews screenshots for visual layout defects.

## 3. Objective
Detect horizontal page overflow, clipped/overlapping elements, unusable navigation, unreachable controls, non-scrollable wide tables, modals larger than the screen, tiny touch targets, unscaled images and broken wrapping at any supported size.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- Viewports (token appended to the Feature part of evidence filenames):

  | Token | Size | Touch |
  |---|---|---|
  | Mobile375 | 375 × 812 | yes |
  | Mobile390 | 390 × 844 | yes |
  | Tablet | 768 × 1024 | yes |
  | Laptop | 1366 × 768 | no |
  | Desktop | 1920 × 1080 | no |

  Use device emulation (`hasTouch`, `isMobile`, matching device scale factor) for the touch sizes. Optionally test landscape for mobile/tablet.
- Per page and viewport, measure:
  - **Horizontal overflow**: `document.documentElement.scrollWidth > clientWidth`. Identify the widest offending element(s). Wide tables are acceptable **only** if they scroll inside their own container.
  - **Overlap**: bounding boxes of interactive elements/headings intersecting (excluding parent/child).
  - **Clipping/truncation**: text with `scrollWidth > clientWidth` and no ellipsis/tooltip.
  - **Touch targets** (mobile/tablet): ≥ 44 × 44 CSS px (warn at 24–44 px).
  - **Images**: not stretched, not overflowing, responsive sources load.
  - **Fixed/sticky** headers/footers don't cover content or inputs when the keyboard is open.
- Exercise:
  - Hamburger/sidebar open-close-navigate.
  - Dropdowns and date pickers stay within the viewport.
  - Modals fit and scroll, with the close button reachable.
  - Forms are usable (labels visible, inputs reachable, submit visible).
  - Tables scroll or reflow.
  - Carousels/tabs swipe or tap correctly.
  - Orientation change keeps state.
- Evidence via **qa-screenshot-annotation** using a full-page screenshot at the failing viewport, with the token at the end of the Feature part of the filename (e.g. `BUG-013_Orders_ListMobile375_Annotated_01.png`, per **qa-evidence-naming**). If the defect occurs at several viewports, capture each one and list all filenames in Excel.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence).

## 5. Execution Steps
1. Get the page list (from **qa-page-action-coverage** or the inputs).
2. For each viewport → for each page: set the viewport/emulation → load → wait for network idle → run the measurements → exercise the navigation and components → take a full-page screenshot for visual review.
3. Visually inspect the screenshots for alignment and spacing problems the measurements miss.
4. Evidence for each defect per viewport → Excel → report with a page × viewport matrix.

## 6. Testing Checklist
- [ ] All 5 viewports on every page
- [ ] No page-level horizontal overflow
- [ ] Navigation/sidebar/hamburger usable
- [ ] Tables scroll inside a container or reflow
- [ ] Forms and buttons usable and visible
- [ ] Modals/dropdowns within the viewport, closable
- [ ] Text wraps; no clipping/overlap
- [ ] Images scale correctly
- [ ] Touch targets adequate; tap/swipe works
- [ ] Sticky elements don't hide content
- [ ] Vertical scrolling not trapped

## 7. Expected Results
Every page is fully usable and visually intact at all five viewports, with no page-level horizontal scroll, no overlap/clipping, and working touch navigation.

## 8. Pass/Fail Criteria
- **Pass**: no measured or visual defect for the page at the viewport.
- **Fail**: any defect. The actual result states the viewport, the measurement (e.g. `scrollWidth 920px > 375px`) and the element, plus evidence per affected viewport.
- **Blocked**: the page needs an unavailable state or data (reason required).

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; page list; viewport list (defaults above); orientation (optional); Excel path.

**Outputs**:
- `artifacts/reports/responsive-<YYYYMMDD>.md`: page × viewport matrix (Pass/Fail) + defect table | TC ID | Page | Viewport | Issue | Measurement | Status | Bug ID | Screenshot |
- Excel rows updated; evidence per **qa-screenshot-annotation**
