---
name: qa-ui-ux-testing
description: Use when reviewing the visual quality of single screens - spacing, padding, alignment, fonts and visual consistency, overlapping elements, broken images and missing icons, button states, loading/empty/error states. Use for UI review, visual QA and polish. Keyboard, focus and accessibility checks belong to qa-accessibility-testing; comparisons against a baseline belong to qa-visual-regression-testing.
---

# Skill: UI/UX Testing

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
`qa-ui-ux-testing` — UI/UX Testing

## 2. Description
Combines programmatic DOM/CSS checks with structured visual review to judge consistency and clarity of every page and component state.

## 3. Objective
Find visual inconsistencies, broken assets, and confusing or missing states that hurt usability, even when functionality technically works.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Consistency**: collect the computed styles of repeated components (buttons, inputs, headings, cards). Flag outliers in font-family, font-size, weight, border-radius, height, padding and colour versus the dominant value, and spacing that breaks the visible grid. Compare against the design system/Figma if one is provided.
- **Alignment and overlap**: labels and fields aligned; intersecting bounding boxes between siblings; text clipped inside containers.
- **Assets**: `img` with `naturalWidth === 0` (broken), icon fonts/SVGs that render as empty boxes or tofu, favicon present.
- **States**: for each interactive component, check default, hover, focus, active, disabled and loading. Check that:
  - Buttons show a loading/disabled state during async work and prevent double-submit.
  - **Loading states** exist (skeleton or spinner) for slow requests. Throttle the network or delay the API to see them.
  - **Empty states** have meaningful text and a call to action (use a filter with no results, or a new account).
  - **Error states** are friendly and actionable (force a 500 or offline via request interception).
- **Accessibility** (keyboard operation and traps, visible focus, labels and accessible names, headings, alt text, ARIA, contrast criteria): run **qa-accessibility-testing** on the same pages instead of repeating those checks here.
- Evidence via **qa-screenshot-annotation** (for focus issues, screenshot while the element is focused). Issue types: `Inconsistency`, `Overlap`, `BrokenImage`, `MissingIcon`, `MissingState` (accessibility issue types: see qa-accessibility-testing).
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence).

## 5. Execution Steps
1. Load each page in scope; take a baseline screenshot.
2. Run the style-consistency, overlap and asset scans.
3. Exercise the component states: hover/focus/disabled; loading via throttling; empty via no-result data; error via interception.
4. Hand the pages to qa-accessibility-testing for the keyboard and accessibility pass.
5. Visual review of the screenshots for spacing and alignment.
6. Evidence → Excel → report.

## 6. Testing Checklist
- [ ] Spacing/padding/alignment consistent
- [ ] Fonts and sizes consistent
- [ ] No overlapping or clipped elements
- [ ] No broken images; icons render
- [ ] Button states incl. disabled/loading
- [ ] Loading indicators for async operations
- [ ] Empty states meaningful
- [ ] Error states friendly and actionable
- [ ] Accessibility checks handed to qa-accessibility-testing

## 7. Expected Results
A visually consistent UI with all assets rendered. Every component has clear states.

## 8. Pass/Fail Criteria
- **Pass**: no defects on the page/component under all checks.
- **Fail**: any defect, with the actual result (element, measured style/state) + evidence.
- **Blocked**: a state cannot be produced (e.g. cannot simulate an error); give the reason.

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; pages/components in scope; design system or reference (optional); Excel path.

**Outputs**:
- `artifacts/reports/ui-ux-<YYYYMMDD>.md`: | TC ID | Page | Component | Check | Expected | Actual | Severity | Status | Bug ID | Screenshot |
- Excel rows updated; evidence per **qa-screenshot-annotation**
