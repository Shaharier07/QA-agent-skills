# QA Skills & Agents Validation Report — 2026-12-08

Auditor: `qa-checker` (run as a **subagent**, so it could not dispatch agents)
Scope: 11 skills (`.claude/skills/*/SKILL.md`) and 12 agents (`.claude/agents/*.md`)
Environment: **no target application, no credentials** (the user removed the sample app on purpose). Every app-dependent execution is **BLOCKED**. None is PASS.
Mechanical evidence (scratch, outside the project): `/private/tmp/claude-501/s/081118026584/scratchpad/checker/`
- `annotate_verbatim.js`, `write_refs_verbatim.py` and `oracle_verbatim.js` were extracted from the SKILL.md files by awk, without editing.
- `shot_test.js`: Playwright 1.65.2 with the cached chromium-1255 (Chromium 159.0.8154.6) renders a synthetic page through `setContent`.
- `artifacts/screenshots/original|annotated/*.png`
- `excel_test.py` with its output in `excel_test_result.json`
- `oracle_test.js` with its output in `oracle_test_result.txt`

---

## A. Skills Report

| Skill Name | Configuration | Execution | Status |
|---|---|---|---|
| qa-page-action-coverage | Valid. All 9 sections are present. Page and action ledgers are separate, with separate coverage %. All 6 common rules are stated explicitly. | Not run: no target app | BLOCKED |
| qa-functional-testing | Valid, with gaps. There is no explicit "never Pass without execution" rule. Evidence depends on qa-screenshot-annotation, but the naming rule is inlined. | Not run: no target app | BLOCKED |
| qa-calculation-testing | Valid, with gaps. There is no production / write-authorisation rule or input. The oracle mixes units (`pct` is a percent, `vatRate` is a fraction). It hard-codes 2 dp. The "half-case" example 8.0955 is not actually a half-case. | Oracle snippet verified: 19.99×3, −10%, 15% VAT gives VAT **8.10** and total 62.07. 45.50×15% gives **6.83**. Running against an app was not possible. Evidence: `oracle_test_result.txt` | BLOCKED |
| qa-react-admin-vendor-sync | Valid, with gaps. There is **no Excel preservation / "update only" rule**. There is no explicit "never Pass without execution" rule. | Not run: needs Admin and Vendor accounts | BLOCKED |
| qa-rtl-language-testing | Valid, with gaps. There is **no production / write-authorisation rule**, even though it runs create/update sanity flows. | Not run: no target app | BLOCKED |
| qa-theme-testing | Valid, with gaps. There is no production rule and no explicit "no silent skip" rule. "Blocked" is conflated with "Not applicable – no theme support". | Not run: no target app | BLOCKED |
| qa-responsive-testing | Valid, with gaps. There is no production rule. The 5 viewports are correct: 375×812, 390×844, 768×1024, 1366×768, 1920×1080. | Not run: no target app | BLOCKED |
| qa-ui-ux-testing | Valid, with gaps. There is no production rule, although its double-submit checks write data. | Not run: no target app | BLOCKED |
| qa-api-integration-testing | Valid. Secrets are masked and test-data / production rules are present. There is no explicit "never Pass without execution" rule. | Not run: no API or credentials | BLOCKED |
| qa-regression-testing | Valid, with gaps. There is no production / write-authorisation rule, although it re-executes write TCs. "Never copy the previous status forward" is stated. | Not run: no target or baseline | BLOCKED |
| qa-screenshot-annotation | Valid, with **code defects**: see D-1 to D-6. | Executed mechanically on a synthetic page. Both PNGs were saved with the same name and correct PNG magic. The `_02` no-overwrite rule produced `..._20261208_02.png`. I looked at the annotated PNGs: rectangle, arrow and text are visible in the desktop case. **In the right-edge mobile case the label is truncated and the page/component is missing.** The Excel cell equals the exact filenames, other cells are unchanged, and the generic text "Screenshot attached" / "N/A" is rejected. **An empty file list is accepted** and the cell is left blank on a Fail row. A missing TC row raises `StopIteration`. A multi-sheet workbook fails. Evidence: `artifacts/screenshots/*`, `excel_test_result.json` | PARTIAL |

## B. Agents Report

| Agent Name | Configuration | Skills Mapping | Execution | Status |
|---|---|---|---|---|
| qa-engineer | Valid (10/10 sections; "Does not do" stated) | Pass (+ extra none) | Not run: could not dispatch | NOT TESTED |
| qa-test-analyst | Valid | Pass (+ page-action-coverage, justified) | Not run: could not dispatch | NOT TESTED |
| sdet-automation-engineer | Valid | Pass | Not run: could not dispatch | NOT TESTED |
| test-architect | Valid. It overlaps qa-lead on "coverage review" with no stated boundary. | Pass (all 11) | Not run: could not dispatch | NOT TESTED |
| qa-lead | Valid, with gaps. **There is no "Does not do" section.** It overlaps test-architect (coverage review) and bug-reporting-agent ("catch duplicates"). | Pass (+ screenshot-annotation for audit) | Not run: could not dispatch | NOT TESTED |
| qa-manager | Valid | Pass | Not run: could not dispatch | NOT TESTED |
| calculation-logic-agent | Valid. Its report name `calculation-<YYYYMMDD>.md` differs from the skill's `calculation-<module>-<YYYYMMDD>.md`. | Pass (+ api-integration, justified) | Not run: could not dispatch | NOT TESTED |
| react-integration-agent | Valid | Pass | Not run: could not dispatch | NOT TESTED |
| rtl-localization-agent | Valid | Pass (+ page-action-coverage, discovery only) | Not run: could not dispatch | NOT TESTED |
| responsive-theme-agent | Valid. It reduces the full theme scan to Desktop and Mobile375, which is documented but conflicts with test-architect's target "2 themes × all pages". | Pass (+ ui-ux, bounded) | Not run: could not dispatch | NOT TESTED |
| bug-reporting-agent | Valid, with gaps. Its `bug-register.md` has 13 columns, while qa-screenshot-annotation defines the same file with 9 different columns. | Pass (+ regression, justified) | Not run: could not dispatch | NOT TESTED |
| qa-checker | Valid, with gaps. **It has no "Reporting Format" section.** Its output path is `artifacts/validation/`, but the user asked for `validation/`. Its filename regex `^TC_\d+_` is inconsistent with the skill's `TC_\w+`. | Pass (all 11) | Self-audit cannot be executed | NOT TESTED |

All agent frontmatter `name` values match their filenames. Every declared skill exists as a folder. To run agent executions: `claude --agent qa-checker` with a controlled target that contains seeded defects.

## C. Special Validation

| Capability | Method | Evidence | Status |
|---|---|---|---|
| Every-page testing | Static review only; no app | qa-page-action-coverage §4–5 | BLOCKED |
| Every-action testing (tracked separately from pages) | Static review: separate ledgers and separate % | qa-page-action-coverage §9 | BLOCKED |
| Calculation testing | Oracle snippet run in node; app run not possible | `oracle_test_result.txt` (8.10 / 62.07 / 6.83) | BLOCKED (oracle OK) |
| Admin→Vendor sync | Static review only | qa-react-admin-vendor-sync | BLOCKED |
| RTL / language switching | Static review only | qa-rtl-language-testing | BLOCKED |
| Dark / light mode | Static review only | qa-theme-testing | BLOCKED |
| Responsive (5 viewports) | Static review: the 5 sizes are correct | qa-responsive-testing §4 | BLOCKED |
| Screenshot capture + annotation | annotate() run verbatim; PNGs viewed | `annotated/TC_001_Order_AmountMismatch_Desktop_20261208.png` is OK. `annotated/TC_002_Order_Overflow_Mobile375_20261208.png` has a truncated label and no page/component. | PARTIAL |
| Screenshots saved locally | `ls`, PNG magic bytes, same name in both folders, `_02` rule | `artifacts/screenshots/original|annotated/` (3 + 3 files; magic `89504e470d0a1a0a`) | PASS (synthetic page) |
| Exact filenames in Excel | write_refs() run verbatim; reopened independently with openpyxl | `excel_test_result.json`: the cell exactly equals `TC_001_..._20261208.png; TC_001_..._20261208_02.png`; only 4 allowed cells changed; generic text rejected; an empty list is accepted | PARTIAL |

## D. Totals

- Skills created: 11. Statically validated: 11. Executed: 1 mechanically (screenshot-annotation), plus the calculation oracle snippet.
- Agents created: 12. Statically validated: 12. Executed: 0.
- Skills: PASS 0, FAIL 0, PARTIAL 1, BLOCKED 10, NOT TESTED 0.
- Agents: PASS 0, FAIL 0, PARTIAL 0, BLOCKED 0, NOT TESTED 12.
- Special capabilities: PASS 1, PARTIAL 2, BLOCKED 7.
- False PASS count: 0. False FAIL count: 0. No seeded-defect runs were possible, so these counts are not meaningful.

**Missing capabilities / unverified**
- No live execution of any skill against an application.
- No agent dispatch.
- Seeded-defect detection, positive controls and cross-role sync were not exercised.

**Common-rule coverage across skills (explicit statements)**

| Rule | Explicit in | Missing in |
|---|---|---|
| "Never PASS without execution" | page-action-coverage, regression | the other 9 |
| "Never skip silently" | page-action-coverage, calculation (partly) | the others rely on "reason required" for Blocked |
| Production / write authorisation | page-action-coverage, functional, api, sync | calculation, regression, rtl, theme, responsive, ui-ux, screenshot |
| Excel preservation / update-only | all skills except one | react-admin-vendor-sync |

Failures with actual result, and evidence for every issue, are present in all 11 skills.

**Defects and recommended fixes**

| # | File / Section | Problem | Fix |
|---|---|---|---|
| D-1 | qa-screenshot-annotation §4 annotate() | `lx = Math.max(8, x)` never shifts the label left, so the label width becomes `innerWidth - lx - 8`. In the test this gave 78 px at a right-edge element on Mobile375. With the fixed `height="60"`, the description is clipped and the page/component is lost. That breaks the skill's own Fail criterion. | Use `const lw = Math.min(600, innerWidth - 16); const lx = Math.max(8, Math.min(x, scrollX + innerWidth - lw - 8));` with `width=lw`, and `height` ≥ 120 or `overflow:visible`. |
| D-2 | same, `<marker>` | The marker defaults to `markerUnits=strokeWidth`, so with stroke 4 the arrowhead is about 40 px. The line itself is only about 26 px. The arrowhead covers neighbouring data (Subtotal/Discount values were hidden in the test PNG). | Add `markerUnits="userSpaceOnUse"` with marker size 12, and place the label further away, e.g. `y - 90`. |
| D-3 | qa-screenshot-annotation §4 write_refs() | `files=[]` passes both `all()` asserts. The test accepted an empty list, set the row to Fail and left Screenshot Reference blank. | Add `assert files, "no evidence files"`. |
| D-4 | same | A missing TC row raises a bare `StopIteration`, which contradicts the prose ("add it at the end, marked with a note"). | Use `next(..., None)`; if the result is None, append a row with a note. |
| D-5 | same | `ws = wb.active` fails when the test-case sheet is not the active sheet (`StopIteration` in the multi-sheet test). | Take a `sheet` parameter, or search the sheets for the `Test Case ID` header. |
| D-6 | same | `shutil` is imported but no backup is made, and nothing reopens the file to verify, although both are required by the prose. The `assert` checks are stripped under `python -O`. Paths are resolved against the CWD. | Add `shutil.copy(xlsx, xlsx + ".bak")` once, reopen and compare after saving, and raise `ValueError` instead of using `assert`. |
| D-7 | qa-screenshot-annotation regex vs qa-checker regex | The skill uses `TC_\w+`, which accepts `TC_002_X_Order_...` and `TC_ABC_...`. The checker uses `TC_\d+`. Neither restricts the viewport token to the 5 values. | Use one regex: `^TC_\d+_[A-Za-z0-9]+_[A-Za-z0-9]+_(Mobile375|Mobile390|Tablet|Laptop|Desktop)_\d{8}(_\d{2})?\.png$`. |
| D-8 | qa-calculation-testing §4 oracle | `pct` is a percent but `vatRate` is a fraction, and this is undocumented. `vatRate=15` gives 809.55. `c()` hard-codes 2 dp and loses 3-dp inputs (1.005 → 100 cents), which breaks the fils/3-dp currencies the skill itself mentions. The example 8.0955 is not a half-case. | Document the units or use `vatPct/100`, parameterise decimals (`10**dp`), parse decimal strings instead of floats, and replace the example with a true half-case (e.g. 6.825). |
| D-9 | calculation, regression, rtl, theme, responsive, ui-ux, screenshot | There is no "no production changes without authorisation" rule, and no write-authorisation input. | Add the standard rule line and the input. |
| D-10 | qa-react-admin-vendor-sync §4 | There is no Excel "update only Actual Result / Status / Bug ID / Screenshot Reference; preserve everything else" rule. | Add the standard line. |
| D-11 | 9 skills (all except page-action-coverage and regression) | There is no explicit "never PASS without execution" or "never skip silently" rule. | Add a common-rules block to §4 of each skill. |
| D-12 | 10 skills ("Evidence via qa-screenshot-annotation") | Evidence depends on another skill with no fallback, so the skill does not work independently. Only page-action-coverage has a fallback. | Copy page-action-coverage's fallback sentence (folders, naming, both PNGs) into each skill. |
| D-13 | qa-theme-testing §8 | "Blocked" is defined as "Not applicable – no theme support". | Define a separate N/A status, or keep it Blocked with the reason. |
| D-14 | qa-lead §4 | There is no "Does not do" section. Coverage review overlaps test-architect, and duplicate-catching overlaps bug-reporting-agent. | Add: "Does not do: define strategy/targets (→ test-architect), merge duplicates/evidence (→ bug-reporting-agent), metrics (→ qa-manager)". |
| D-15 | bug-reporting-agent §8 vs qa-screenshot-annotation §9 | The same file, `artifacts/reports/bug-register.md`, is given 13 columns in one and 9 in the other. | Use a single schema in both. |
| D-16 | qa-checker | There is no "Reporting Format" section. The output path is `artifacts/validation/` while the user wants `validation/`. | Add a §Reporting Format and align the path. |
| D-17 | calculation-logic-agent §8 | The report name differs from the skill's output name. | Align the names. |

## E. Acceptance decision

**NOT READY.**

Blocking items:
- 10 skills are BLOCKED (no target application or credentials).
- 12 agents are NOT TESTED (dispatch impossible from a subagent).
- qa-screenshot-annotation is PARTIAL (D-1 to D-6).
- Exact-filenames-in-Excel is PARTIAL (D-3).
- The common-rule gaps D-9 to D-12 remain.

To re-validate: fix D-1 to D-17, provide a controlled target with seeded defects and credentials, then run `claude --agent qa-checker`.

---

## Addendum: fixes applied after this report (2026-12-08)

> Written by the main session, **not** by the independent checker. Statuses in sections A–C above are unchanged; a new independent `qa-checker` run is needed to change them.

| Defect | Fix | How I re-checked it (scratch: `/private/tmp/claude-501/s/081118026584/scratchpad/checker/v2/`) |
|---|---|---|
| D-1, D-2 | Rewrote `annotate()`: the label is clamped to the viewport and wraps; the label height is estimated; the arrowhead uses `markerUnits=userSpaceOnUse` and is 14px | Mobile375 with an element at the right edge: label box spans 8–367px inside a 375px viewport, the full description and page/component are visible, and the neighbouring values are not hidden (I opened the image) |
| D-3 | `Fail` with no screenshots is rejected | Rejected |
| D-4 | A missing test-case row is appended with a note | Appended as TC_099 with the note |
| D-5 | The sheet is found by its `Test Case ID` header | Workbook with several sheets and the wrong sheet active: correct sheet written; cover sheet intact |
| D-6 | One backup per run; reopen and verify after saving; `raise` instead of `assert` | 1 backup made; verification ran |
| D-7 | One shared filename regex with the 5 viewport tokens, in the skill and the checker | `Phone` token rejected; `Screenshot attached` rejected; a file missing on disk is rejected |
| D-8 | Oracle: units documented, decimals as a parameter, amounts parsed from strings, half-case example is 6.825 | 6.83 / 8.10 / 62.07 correct; `1.005` with dp=3 gives 1.005; with dp=2 it is refused |
| D-9 to D-12 | Common-rules block added to all 11 skills (no PASS without execution, no silent skip, actual results, evidence fallback, Excel preserve, production guard); write-authorisation input added | Static scan: 11 of 11 skills have it |
| D-13 | Theme: Blocked and "Not Executed – Not applicable" separated | Text check |
| D-14 | qa-lead: "Does not do" section added; boundaries with test-architect and bug-reporting-agent stated | Text check |
| D-15 | One bug-register schema, shared by the skill and bug-reporting-agent | Text check |
| D-16 | qa-checker: Reporting Format section added; output path changed to `validation/` | Static scan: all sections present |
| D-17 | Calculation agent report renamed to `calculation-<module>-<YYYYMMDD>.md` | Text check |

**Still open, and the reason the system is NOT READY:** no skill has been run against a real application, and no agent has been run. Those need a target URL, Admin and Vendor credentials, and a `claude --agent qa-checker` run.
