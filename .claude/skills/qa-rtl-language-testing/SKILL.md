---
name: qa-rtl-language-testing
description: Use when an application supports more than one language or any RTL language - every supported language and language switching across the whole app, locale number/date/currency formats, with deep RTL (Arabic, Hebrew, Persian, Urdu) layout checks - direction, alignment, mirrored icons, tables, forms, dropdowns, navigation, mixed RTL/LTR text, overflow - and confirm switching language never breaks functionality. Use for i18n, localization, Arabic/RTL testing.
---

# Skill: RTL & Language Switching Testing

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
`qa-rtl-language-testing` — RTL & Language Switching Testing

## 2. Description
Switches the application through every supported language, verifies translation completeness and correct document direction, inspects RTL layouts component by component, and re-runs key actions in each language to confirm functionality is unaffected.

## 3. Objective
Detect untranslated or wrongly translated strings, a wrong `dir`/`lang`, broken RTL alignment, non-mirrored directional icons, mis-ordered table columns, broken mixed-direction text (bidi), overflow/truncation caused by longer translations, and functions that break after switching language.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- Discover the supported languages from the language switcher, settings, or the URL/locale parameter. Test **every** language, plus RTL in depth for each RTL language.
- Use the app's own switching mechanism (UI switcher) at least once per language. Verify persistence across navigation, refresh and re-login.
- Per page and language, check:
  - `<html dir>` and `lang` (or the container's `dir`) are correct.
  - Untranslated text: visible strings still in the source language, raw keys (`checkout.title`, `{{name}}`), placeholders, tooltips, `alt`/`aria-label`, validation messages, toasts, empty states, emails/PDFs if in scope.
  - RTL layout:
    - Navigation/sidebar on the right; reading order right-to-left.
    - Text aligned to the start (right).
    - Logical spacing (no left-only margins).
    - Table columns ordered from the right.
    - Form labels and fields aligned; checkboxes/radios on the correct side.
    - Dropdown menus open toward the correct side.
    - Breadcrumb and pagination direction reversed.
    - Progress bars and sliders filling from the right.
  - Icons: **directional** icons (back/forward arrows, chevrons, send, undo/redo, list bullets) must be mirrored. **Non-directional** icons (search, checkmark, logos, media play, clocks) must NOT be mirrored. Verify by visual inspection plus the computed `transform` (`matrix(-1, …)` or `scaleX(-1)`).
  - Mixed content: LTR fragments (emails, URLs, codes, phone numbers, product SKUs, numbers with units) inside RTL text keep correct order. Punctuation is not displaced. Numbers and currency follow the locale format.
  - Overflow: longer translations do not overflow buttons, truncate without a tooltip, overlap, or wrap badly. Test at desktop and mobile widths.
- Functional sanity per language: log in, submit a form with a validation error, search/filter, and one create/update flow. All must still work.
- Evidence via **qa-screenshot-annotation** for every issue. Issue types: `Untranslated`, `WrongDirection`, `RTLAlignment`, `IconNotMirrored`, `BidiError`, `TextOverflow`, `LangSwitchBreaks`. Language (and viewport) go at the end of the filename's Feature part, e.g. `BUG-021_Checkout_AddressArabicMobile375_Annotated_01.png` (**qa-evidence-naming**).
- Excel: update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence).

## 5. Execution Steps
1. Detect the languages and the switching mechanism; record the default language.
2. For each language: switch through the UI → verify `dir`/`lang` → crawl the in-scope pages.
3. On each page, run the translation scan (find strings matching the source-language script, raw keys and empty labels).
4. For RTL languages, run the layout/icon/bidi/overflow checks (desktop + one mobile width).
5. Execute the functional sanity flows in each language.
6. Verify persistence (navigate, refresh, re-login); switch back to the default and verify a clean revert.
7. Evidence → Excel → report.

## 6. Testing Checklist
- [ ] All languages discovered and tested
- [ ] Switching via the UI works on every page and persists
- [ ] `dir`/`lang` correct
- [ ] No untranslated strings or raw keys (incl. messages, placeholders, aria, alt)
- [ ] Navigation and sidebar mirrored in RTL
- [ ] Alignment, padding, margins mirrored
- [ ] Tables, forms, dropdowns, modals, pagination, breadcrumbs mirrored
- [ ] Directional icons mirrored; non-directional icons not
- [ ] Mixed RTL/LTR content renders in the correct order
- [ ] Number/date/currency formats correct for the locale
- [ ] No overflow/overlap/truncation from longer text
- [ ] Core functions work in every language

## 7. Expected Results
Every page is fully translated in every language. RTL languages render a correctly mirrored, aligned layout with proper bidi handling. The language choice persists. All functionality works identically in each language.

## 8. Pass/Fail Criteria
- **Pass**: no translation, direction, layout, icon, bidi or functional issue on the page/language combination.
- **Fail**: any issue found. The actual result names the element, the language and the observed behaviour, plus evidence.
- **Blocked**: the language is listed but not selectable, or the locale data is missing (reason required).

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; credentials; list of languages (or auto-detect); pages in scope; reference glossary/translations (optional); Excel path.

**Outputs**:
- `artifacts/reports/i18n-rtl-<YYYYMMDD>.md`: | TC ID | Language | Dir | Page | Component | Check | Expected | Actual | Status | Bug ID | Screenshot |
- Untranslated-string list per language
- Excel rows updated; evidence per **qa-screenshot-annotation**
