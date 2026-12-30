---
name: qa-theme-testing
description: Use when an application offers dark and light (or other) themes - every page in each theme: text readability and WCAG contrast, buttons, inputs, tables, cards, modals, dropdowns, charts, icons, borders, shadows - find components that ignore the selected theme, and verify theme persistence across navigation, refresh and re-login. Use for dark mode / theming QA.
---

# Skill: Dark & Light Mode Testing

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
`qa-theme-testing` — Dark & Light Mode Testing

## 2. Description
Renders every in-scope page in each theme (light, dark, and "system" if offered), measures contrast and colours from computed styles, inspects every component state, and checks theme persistence and switching behaviour.

## 3. Objective
Detect unreadable text, insufficient contrast, components with hard-coded colours that don't follow the theme, invisible icons/borders, flashes of the wrong theme, and theme preferences that are lost.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- Switch theme through the app's own control. Also test `prefers-color-scheme` emulation if a "system" option exists.
- Per page and theme:
  - **Contrast**: for each visible text element, compute the contrast ratio between the text colour and the nearest opaque background (WCAG relative luminance). Thresholds: ≥ 4.5:1 for normal text, ≥ 3:1 for large text (≥ 24 px, or 18.66 px bold) and for UI component boundaries/icons. Include placeholder text, disabled text, links, and table headers.
  - **Theme adherence**: in dark mode, flag large surfaces with near-white backgrounds (e.g. all RGB channels > 230) and text that is near-black. In light mode, flag the reverse. Typical offenders: cards, modals, dropdown menus, date pickers, toasts, tables, iframes/embeds, charts (axis/legend colours), code blocks, third-party widgets, images with transparent backgrounds, SVG icons with hard-coded fills.
  - **States**: hover, focus, active, disabled, selected, error, and success, for buttons, inputs, tabs, rows and links.
  - Borders, dividers and shadows are visible but not glaring; scrollbars and form controls use `color-scheme`.
- Persistence: change the theme → navigate → hard refresh → open in a new tab → log out/in. Check for a flash of the wrong theme on load.
- Switching must not reset form input or break functionality.
- Evidence via **qa-screenshot-annotation**: annotate the offending component and include the measured ratio in the label (e.g. `Contrast 1.54:1 < 4.5:1`). Issue types: `LowContrast`, `ThemeNotApplied`, `InvisibleIcon`, `ThemeNotPersisted`, `ThemeFlash`.
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence).

## 5. Execution Steps
1. Detect the theme controls and options; record the default.
2. For each theme, for each page in scope: load → wait for network idle → run the contrast scan → run the theme-adherence scan → open modals/dropdowns/menus and scan again → check component states.
3. Run the persistence and flash checks.
4. Visually review the screenshots of both themes side by side for anything the measurements miss (charts, images, icons).
5. Evidence → Excel → report.

## 6. Testing Checklist
- [ ] Both (or all) themes on every page
- [ ] Text contrast ≥ 4.5:1 (≥ 3:1 for large text / UI)
- [ ] Buttons, inputs, selects, dropdowns, modals, cards, tables, tabs, toasts, charts
- [ ] Icons, borders, dividers, shadows visible
- [ ] Hover/focus/disabled/error states readable
- [ ] No hard-coded light/dark surfaces
- [ ] Theme persists across navigation, refresh, new tab, re-login
- [ ] No wrong-theme flash on load
- [ ] Switching keeps form data and functionality

## 7. Expected Results
All content is readable and every component follows the selected theme in every state. The preference persists, and switching has no functional side effects.

## 8. Pass/Fail Criteria
- **Pass**: no contrast violation, no theme-adherence issue, persistence OK for the page/theme.
- **Fail**: any violation. The actual result includes the element, the colours/ratio and the theme, plus evidence.
- **Blocked**: a theme exists but cannot be exercised (switch broken before testing, page unreachable, missing permission). State the reason.
- **Not Executed – Not applicable**: the app has no theme support at all. Record it this way, never as Pass.

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; pages in scope; themes (auto-detect if omitted); contrast thresholds (default WCAG AA); Excel path.

**Outputs**:
- `artifacts/reports/theme-<YYYYMMDD>.md`: | TC ID | Theme | Page | Component | Check | Measured | Threshold | Status | Bug ID | Screenshot |
- Excel rows updated; evidence per **qa-screenshot-annotation**
