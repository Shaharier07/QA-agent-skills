---
name: qa-accessibility-testing
description: Use when checking whether an application is usable by people with disabilities or keyboard-only users - WCAG conformance, keyboard navigation and traps, visible focus, accessible names and form labels, colour contrast, heading structure, image alt text, ARIA on modals, menus and dropdowns, screen-reader output, zoom/reflow and responsive accessibility. Also for "a11y audit", "is this accessible", "WCAG check".
---

# Skill: Accessibility Testing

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
Evaluates accessibility against WCAG. The default target is **WCAG 2.2 level AA**; use the project's own target (e.g. 2.1 AA, AAA, EN 301 549) when one is given.
- **In scope:** semantic structure, keyboard operation, focus, accessible names and labels, forms and errors, contrast in the default theme, images and icons, ARIA widgets (modals, menus, dropdowns, tabs, comboboxes), dynamic messages, language and page titles, zoom and reflow, target size, motion, and repeating the key checks at a mobile viewport.
- **Not in scope (owner):** contrast in every other theme → qa-theme-testing, which uses the same WCAG method. Visual polish → qa-ui-ux-testing. This skill does not give legal certification. An automated pass alone never means "accessible".

## 2. When to activate
- Accessibility audits; UI testing (together with functional and ui-ux); public-facing or regulated products.
- New components (modal, menu, form, table); redesigns; complaints from keyboard or screen-reader users.

## 3. Required inputs
- URL(s) or build, pages and templates in scope, the roles needed to reach them, and the WCAG target (default 2.2 AA).
- Whatever tooling is available, found through the hero's *Environment and tool discovery*: e.g. axe-core, Lighthouse or pa11y if installed, the browser tool's accessibility tree / ARIA snapshot, and a screen reader if one is available (VoiceOver, NVDA).

## 4. Workflow
For each page or template (test one instance of a repeated template, plus any variants):
1. **Automated scan** if a tool is available. Record rule IDs and impact levels. It finds only part of the problems, so every step below is still done by hand.
2. **Structure:** landmarks (`header`, `nav`, `main`, `footer`); exactly one `h1`; headings in order without skipped levels; real lists and tables (`th` with `scope` or headers); `lang` set on `html` (3.1.1); a meaningful, unique `title` (2.4.2).
3. **Keyboard** (2.1.1, 2.1.2, 2.4.3):
   - Tab through the whole page: the order is logical, every interactive element is reachable, and there is no keyboard trap.
   - Enter/Space activate controls; arrow keys work inside menus, tabs and radio groups.
   - Esc closes modals and menus, and focus returns to the trigger.
4. **Focus visible** (2.4.7, 1.4.11, 2.4.11): every focused element shows an indicator with ≥ 3:1 contrast against its surroundings, and the focused element is not hidden behind sticky headers or overlays. `outline: none` without a replacement is a Fail.
5. **Names and labels** (1.3.1, 2.4.6, 2.5.3, 4.1.2):
   - Buttons, links and icon-only controls have accessible names that match any visible label.
   - Form inputs have programmatic labels; placeholders are not labels.
   - Required fields are announced.
6. **Errors** (3.3.1, 3.3.2, 3.3.3): errors are announced, identify the field, are linked to it (`aria-describedby`) and suggest a fix. Colour is never the only signal (1.4.1).
7. **Contrast** (1.4.3, 1.4.11), in the default theme: ≥ 4.5:1 for normal text; ≥ 3:1 for large text and for UI component boundaries and icons. Use the WCAG relative-luminance method described in qa-theme-testing.
8. **Images** (1.1.1): informative images have meaningful `alt`; decorative ones have `alt=""` or `aria-hidden`; text inside images has an equivalent.
9. **Widgets:**
   - Modals have `role="dialog"`, `aria-modal`, a label, focus kept inside them, and focus returned on close.
   - Menus, dropdowns and comboboxes follow their ARIA pattern (`aria-expanded`, `aria-controls`, the selected state).
   - Tabs and accordions have the correct roles and states.
10. **Dynamic content** (4.1.3): toasts, validation messages and loading results use `role="status"`/`"alert"` or live regions.
11. **Zoom and reflow** (1.4.4, 1.4.10): at 200% text size and at a 320 CSS px width, nothing is lost or overlapping and there is no horizontal scrolling for text.
12. **Targets and motion:** targets are ≥ 24×24 CSS px or have enough spacing (2.5.8, AA). Animation respects `prefers-reduced-motion` (2.3.3 is AAA, so under an AA target this is an Observation).
13. **Mobile viewport:** repeat steps 3–5 and 9 at one mobile size (the full viewport matrix belongs to qa-responsive-testing).
14. **Screen reader** (optional, when available): read the main journey and confirm what is announced.

## 5. Validation rules
- Every finding names the WCAG success criterion and level. A best practice that maps to no criterion is reported as an **Observation**.
- Severity: **Critical** (blocks a task for a group of users, e.g. keyboard trap, unlabelled submit button), **Serious**, **Moderate**, **Minor**. Automated "impact" values may be used as a starting point.
- Confirm automated findings by hand before reporting them; automated tools give false positives.

## 6. Dependencies
qa-theme-testing (contrast in other themes), qa-responsive-testing (viewport matrix), qa-ui-ux-testing (component states), qa-screenshot-annotation (evidence; for focus issues, capture while the element is focused), qa-issue-management (duplicate check).

## 7. Output format
`artifacts/reports/accessibility-<YYYYMMDD>.md`:
```
| Page | Element / component | Issue | WCAG SC | Level | Severity | Who is affected | Steps to reproduce | Status | Bug ID | Evidence |
```
Plus the tab-order log per page, the automated tool and version used (or "manual only"), and the criteria not tested with reasons.
Issue types: `KeyboardTrap`, `NotKeyboardOperable`, `NoFocusIndicator`, `MissingName`, `MissingLabel`, `LowContrast`, `MissingAlt`, `HeadingOrder`, `AriaMisuse`, `NotAnnounced`, `Reflow`, `TargetSize`.

## 8. Limitations and safety
- Read-only by default. Submit forms only where writes are authorised.
- Do not inject third-party scripts (such as a CDN copy of axe-core) into production pages without authorisation. Prefer locally installed tools.
- Mark checks you could not perform for lack of a tool (e.g. no screen reader available) as **Blocked**, with the reason (`universal-qa-rules §9`). A check that does not apply to the platform is `N/A – <reason>`.

## 9. Example
Checkout page, WCAG 2.2 AA:
- **Keyboard:** the "Apply coupon" button is a `div` with a click handler, so Tab skips it.
  - Fails 2.1.1 (Level A). Severity Critical: keyboard users cannot apply a coupon.
  - Evidence: an annotated screenshot plus the tab-order log.
- **Contrast:** the error text `#FF6B6B` on white measures 2.78:1.
  - Fails 1.4.3 (Level AA): normal-size text needs 4.5:1.
  - Severity Serious. Evidence: an annotated screenshot labelled `2.78:1 < 4.5:1`.

## 10. Quality criteria
- Every in-scope page has results for steps 2–12, each with Pass, Fail, or a reason it was not done.
- Every Fail cites a WCAG criterion, a severity, the affected users and reproduction steps.
- Automated results were confirmed by hand.
- The report never says "accessible" or "compliant" based on automated scans alone.
