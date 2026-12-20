---
name: qa-ui-ux-testing
description: UI/UX quality testing - spacing, padding, alignment, fonts and visual consistency, overlapping elements, broken images and missing icons, button states, loading/empty/error states, keyboard navigation, visible focus indicators and accessibility basics. Use for UI review, visual QA, polish and a11y-basics checks.
---

# Skill: UI/UX Testing

## 1. Skill Name
`qa-ui-ux-testing` — UI/UX Testing

## 2. Description
Combines programmatic DOM/CSS checks with structured visual review to judge consistency, clarity and basic accessibility of every page and component state.

## 3. Objective
Find visual inconsistencies, broken assets, confusing or missing states, and keyboard/accessibility barriers that hurt usability, even when functionality technically works.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every issue has evidence: actual + annotated screenshot via **qa-screenshot-annotation**, named per **qa-evidence-naming**, after a duplicate check in **qa-issue-management**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite), and write the exact filename(s) into Excel. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Consistency**: collect the computed styles of repeated components (buttons, inputs, headings, cards). Flag outliers in font-family, font-size, weight, border-radius, height, padding and colour versus the dominant value, and spacing that breaks the visible grid. Compare against the design system/Figma if one is provided.
- **Alignment and overlap**: labels and fields aligned; intersecting bounding boxes between siblings; text clipped inside containers.
- **Assets**: `img` with `naturalWidth === 0` (broken), missing `alt`, icon fonts/SVGs that render as empty boxes or tofu, favicon present.
- **States**: for each interactive component, check default, hover, focus, active, disabled and loading. Check that:
  - Buttons show a loading/disabled state during async work and prevent double-submit.
  - **Loading states** exist (skeleton or spinner) for slow requests. Throttle the network or delay the API to see them.
  - **Empty states** have meaningful text and a call to action (use a filter with no results, or a new account).
  - **Error states** are friendly and actionable (force a 500 or offline via request interception).
- **Keyboard**: Tab through each page. The order must be logical, there must be no keyboard trap, every interactive element must be reachable, and Enter/Space must activate controls. Esc closes modals, and focus returns to the trigger.
- **Visible focus indicator**: after keyboard focus, each element shows an outline or box-shadow with ≥ 3:1 contrast. `outline: none` without a replacement is a Fail.
- **Accessibility basics**: inputs have labels, buttons have accessible names, headings are in order, `lang` is set, and colour is not the only signal. Use axe-core if available and include its rule IDs.
- Evidence via **qa-screenshot-annotation** (for focus issues, screenshot while the element is focused). Issue types: `Inconsistency`, `Overlap`, `BrokenImage`, `MissingIcon`, `MissingState`, `NoFocusIndicator`, `KeyboardTrap`, `A11y`.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference.

## 5. Execution Steps
1. Load each page in scope; take a baseline screenshot.
2. Run the style-consistency, overlap and asset scans.
3. Exercise the component states: hover/focus/disabled; loading via throttling; empty via no-result data; error via interception.
4. Do a keyboard pass: Tab through, recording the order and the focus visibility per element.
5. Run axe-core (optional) and the manual accessibility basics.
6. Visual review of the screenshots for spacing and alignment.
7. Evidence → Excel → report.

## 6. Testing Checklist
- [ ] Spacing/padding/alignment consistent
- [ ] Fonts and sizes consistent
- [ ] No overlapping or clipped elements
- [ ] No broken images; icons render; alt text present
- [ ] Button states incl. disabled/loading
- [ ] Loading indicators for async operations
- [ ] Empty states meaningful
- [ ] Error states friendly and actionable
- [ ] Logical tab order, no keyboard trap
- [ ] Visible focus indicator on every focusable element
- [ ] Labels / accessible names / heading order

## 7. Expected Results
A visually consistent UI with all assets rendered. Every component has clear states. The app is fully operable by keyboard, with a visible focus indicator throughout.

## 8. Pass/Fail Criteria
- **Pass**: no defects on the page/component under all checks.
- **Fail**: any defect, with the actual result (element, measured style/state) + evidence.
- **Blocked**: a state cannot be produced (e.g. cannot simulate an error); give the reason.

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; pages/components in scope; design system or reference (optional); Excel path.

**Outputs**:
- `artifacts/reports/ui-ux-<YYYYMMDD>.md`: | TC ID | Page | Component | Check | Expected | Actual | Severity | Status | Bug ID | Screenshot |
- Keyboard tab-order log per page
- Excel rows updated; evidence per **qa-screenshot-annotation**
