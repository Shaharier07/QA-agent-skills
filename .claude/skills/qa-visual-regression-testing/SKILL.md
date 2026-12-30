---
name: qa-visual-regression-testing
description: Use when the UI must be compared with an earlier version or approved reference - after a release, redesign, CSS/framework upgrade or dependency bump - to find unintended layout shifts, missing or overlapping components, spacing, alignment, typography or colour changes across viewports, themes and RTL/LTR. Also to create or update a visual baseline.
---

# Skill: Visual Regression Testing

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `evidence-rules §5`.

## 1. Purpose and scope
Finds unintended visual changes by comparing **current** screenshots with a **baseline** of the same page, in the same state and conditions.
- **In scope:** baseline management, controlled capture, comparison, and classifying each difference (regression, expected change, dynamic data, rendering noise) across viewports, themes and text directions.
- **Not in scope (owner):** visual defects on a single screen with no baseline → qa-ui-ux-testing, qa-responsive-testing, qa-theme-testing, qa-rtl-language-testing. Differences between browsers → qa-cross-browser-testing (which may use this skill's comparison method).

## 2. When to activate
- After a deploy, redesign, CSS or design-system change, framework or UI-library upgrade.
- Within cross-browser validation, and within UI testing when a baseline exists.
- When the user asks to create or refresh a baseline.

## 3. Required inputs
- **Baseline source**, one of:
  - the project's existing visual snapshots (e.g. from an existing visual-test suite);
  - screenshots from a previous approved release or build;
  - an approved design reference (say so: this compares design against implementation, not version against version).
- Pages and states in scope (default, open modal, filled form, error state), and the viewports, themes and languages in scope.
- A stable data state: seeded test data or dedicated test accounts.

If no baseline exists, capture one, report "baseline created – no regressions can be claimed in this run", and stop.

## 4. Workflow
1. **Fix the capture conditions** and record them: browser and version, viewport, device scale factor, OS, theme, language, test account and data.
2. **Stabilise the page before every capture:**
   - wait for network idle and `document.fonts.ready`;
   - disable animations and transitions (reduced-motion emulation or an injected style);
   - hide the caret, and scroll to the same position;
   - use the same feature flags.
3. **Ignore dynamic content only when justified, and only in the comparison**, e.g. clocks, relative dates, avatars, ads, live charts or carousels. An ignore region leaves those pixels out of the diff calculation. It is never painted on, blurred into or cut out of an image: baseline, current and diff images keep everything visible (evidence-rules §5). Do not use a capture tool's `mask` option, because it paints over the screenshot. List every ignore region with its reason in the report, and never ignore the area under test.
4. **Capture** each page × state × viewport × theme × language in the matrix. Name baselines `artifacts/visual-baseline/<PageKey>_<State>_<Viewport>_<Theme>_<Lang>.png` and current images the same way under `artifacts/visual-current/`.
5. **Compare** with whatever is available: an existing visual-test tool in the project (e.g. Playwright `toHaveScreenshot`, BackstopJS, Percy), pixelmatch, or ImageMagick `compare`. Produce a diff image and a diff percentage. If no diff tool exists, build a side-by-side image with qa-screenshot-annotation's `evidence_image.py combine`, inspect it by eye, and say so in the report.
6. **Inspect every difference** above the noise threshold (default 0.1% of pixels; the project's own threshold wins):

   | Classification | Meaning |
   |---|---|
   | Regression | An unintended change: shifted layout, missing or overlapping component, broken spacing, alignment, typography or colour, wrong direction in RTL |
   | Expected change | Matches release notes, a ticket or a design |
   | Dynamic data | Different data, not different UI. Confirm by recapturing with the same data |
   | Rendering noise | Anti-aliasing or font hinting with no visible effect |
   | Needs review | Cannot be decided; ask the owner |

7. **Report** regressions through the Issue Evidence Workflow (evidence-rules §1): a combined image (baseline | current | diff) plus an annotated current screenshot. All panels are the unaltered captures; a diff image is shown beside them, never instead of them.
8. **Update the baseline** only for differences classified as Expected change, and only with the user's or owner's approval. Keep the old baseline file.

## 5. Validation rules
- Compare only like with like: same viewport, scale, browser, theme, language, data and state. Otherwise the comparison is invalid; recapture.
- Never report a dynamic-data difference as a visual bug without recapturing with the same data.
- Recapture a suspected regression once to rule out flakiness.

## 6. Dependencies
qa-screenshot-annotation (evidence, combined images), qa-responsive-testing / qa-theme-testing / qa-rtl-language-testing (their matrices), qa-cross-browser-testing (browser comparisons), qa-issue-management (duplicate check), qa-cpu-resource-guard (large capture matrices).

## 7. Output format
`artifacts/reports/visual-regression-<YYYYMMDD>.md`:
```
| Page | State | Viewport | Theme | Lang | Baseline file | Current file | Diff % | Classification | Impact | Bug ID | Evidence |
```
Plus the capture conditions, the list of ignore regions with reasons, and the baseline updates (approved by whom).
Issue types: `LayoutShift`, `MissingComponent`, `Overlap`, `Spacing`, `Alignment`, `Typography`, `Colour`, `DirectionRTL`.

## 8. Limitations and safety
- Read-only. Capturing states that need writes (e.g. a filled cart) uses self-created test data on authorised environments.
- Results depend on identical conditions. Rendering differs between OS and GPU, so baselines from another machine are noisy; say so.
- Pixel diffs do not judge whether something looks right. Every reported difference needs human-style inspection.

## 9. Example
Product list, Desktop 1920×1080, light, EN.
- **Diff:** 3.4%, caused by the "Add to cart" button moving 12 px below the card edge.
  - Not in the release notes, and recaptured with the same data → **Regression**, `Overlap`.
  - Evidence: a combined image (baseline | current | diff) plus an annotated current screenshot.
- **Second difference:** a different "Last updated" time. Ignored in the comparison as dynamic, still visible in every image, with the reason recorded.

## 10. Quality criteria
- Every matrix cell was compared under recorded, identical conditions, or marked invalid with a reason.
- Every difference above the threshold has a classification.
- Every regression has baseline, current and diff evidence.
- No baseline was changed without approval.
