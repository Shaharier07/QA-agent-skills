---
name: qa-cross-browser-testing
description: Use when an application must work across the browsers it supports - checking layout, navigation, forms, JavaScript behaviour, browser-specific rendering, console errors, file upload/download and responsive behaviour in each browser and building a browser compatibility matrix. Also for "works in Chrome but not Safari/Firefox" reports.
---

# Skill: Cross-Browser Testing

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
Validates that critical functionality and layout behave the same in every **supported** browser, and identifies browser-specific failures.
- **In scope:** rendering and layout, navigation, forms and inputs, JavaScript features, console errors, file upload and download, and a small set of viewports per browser.
- **Not in scope (owner):** the full viewport matrix → qa-responsive-testing. Pixel-level comparison against a baseline → qa-visual-regression-testing (used here for side-by-side diffs). Deciding the root cause of a failure → qa-failure-root-cause-analysis.

## 2. When to activate
- Before a release; after front-end, CSS or polyfill changes.
- "Works in browser X, not in Y" reports; projects with a documented browser support policy.

## 3. Required inputs
- **The supported-browser list**, from the project's docs, a `browserslist` entry in `package.json` or `.browserslistrc`, or the requirements. If none is defined, ask. If the user leaves it to you, use current Chrome, Firefox, Safari (WebKit) and Edge, and state that this was an assumption.
- **The available infrastructure**, found through the hero's *Environment and tool discovery*: e.g. installed Playwright engines (Chromium, Firefox, WebKit), locally installed browsers, a Selenium Grid, or a cloud browser service the user has configured. Never assume one exists.
- The critical flows and pages in scope, test accounts, and write authorisation.

## 4. Workflow
1. **Matrix.** Pick a reference browser (the most used, or the one where the flow is known to work), then list browser × version × OS × viewport (one desktop size plus one mobile size per browser).
2. **Fidelity.** Record what each environment really is: a Playwright WebKit build is not identical to Safari on macOS or iOS; device emulation is not a real device; Chromium-based Edge differs mainly in OS integration. Report findings with this caveat.
3. **Run the same flows** in every browser, in the same order and with the same data:
   - **Rendering:** grid/flex layouts, sticky elements, fonts and icon fonts, SVG, `:has()` and other recent CSS, scrollbars, form-control styling.
   - **Navigation:** links, back/forward, deep links, new tabs, redirects.
   - **Forms:** date/time pickers, number inputs, autofill, validation messages, select/combobox, paste, IME/RTL input where relevant.
   - **JavaScript:** console errors and unsupported APIs (e.g. `structuredClone`, `Intl` features, clipboard), feature detection and polyfills.
   - **Files:** upload through the file chooser and drag and drop; download triggers, filenames and encoding; previews (PDF, images).
   - **Storage and session:** cookies (SameSite, third-party), localStorage, behaviour after browser restart.
   - **Responsive:** the two chosen viewports only.
4. **Compare with the reference.** Every difference gets a side-by-side screenshot (combined image) and is reproduced a second time before it is reported.
5. **Isolate:** does it fail in one browser, in one engine family (WebKit / Gecko / Blink), or everywhere? A failure everywhere is not a browser issue; send it through the normal Issue Evidence Workflow (evidence-rules §1).

## 5. Validation rules
- A browser-specific bug fails in some browsers and passes in the reference, under the same data and steps.
- Unsupported browsers and versions are not reported as bugs. Note them as an **Observation** if the user's audience uses them.
- Confirm every finding once more, ideally in a second environment of the same browser (real Safari vs WebKit build) when available.

## 6. Dependencies
qa-visual-regression-testing (comparison method), qa-responsive-testing (full viewport matrix), qa-failure-root-cause-analysis (category "browser compatibility" vs app bug), qa-screenshot-annotation (combined evidence), qa-issue-management (duplicate check), qa-cpu-resource-guard (one browser engine at a time when CPU is high).

## 7. Output format
`artifacts/reports/cross-browser-<YYYYMMDD>.md`, the compatibility matrix:
```
| Flow / page | Check | Chrome x | Firefox x | Safari/WebKit x | Edge x | Notes | Bug ID | Evidence |
```
Cells hold Pass / Fail / Blocked / Not Executed. Then the environment list (real browser vs engine build vs emulation) and the browser-specific issues with reproduction steps.
Issue types: `Rendering`, `Layout`, `Navigation`, `FormControl`, `JsError`, `UnsupportedApi`, `FileHandling`, `Storage`.

## 8. Limitations and safety
- Coverage is limited to the infrastructure that actually exists. List every supported browser you could not test as Blocked, with the reason, e.g. not available on this machine (`universal-qa-rules §9`).
- Use one browser engine at a time when CPU is high (qa-cpu-resource-guard).
- Writes only on authorised environments, with self-created data.

## 9. Example
Flow: upload a profile photo.
- Chrome, Firefox and Edge pass.
- WebKit: the "Choose file" button opens the dialog, but the preview stays blank, and the console shows `TypeError: createImageBitmap is not a function` for HEIC files.
- Reproduced twice. Real Safari is not available, so the finding is reported against the WebKit build with that caveat.
- Classified `UnsupportedApi`; evidence is a combined image (Chrome | WebKit) plus the console excerpt.

## 10. Quality criteria
- Every supported browser has a column, with results or a reason.
- Every critical flow was run in every available browser.
- Every browser-specific finding was compared with the reference and reproduced.
- Environment fidelity is stated for every column.
