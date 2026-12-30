---
name: qa-calculation-testing
description: Use when an application computes numbers or applies business rules - subtotal, discount, VAT/tax, service charge, commission, grand total, percentages, rounding and decimal precision, date/time/quantity/currency math - by independently computing expected values and comparing with UI and API results. Use for invoices, carts, orders, payouts, reports, dashboards.
---

# Skill: Calculation & Business Logic Testing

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
`qa-calculation-testing` — Calculation & Business Logic Testing

## 2. Description
Treats every number the application shows or stores as a claim to verify. Builds an independent oracle (an expected-value calculation done outside the application), applies the business rules and rounding policy, and compares field by field with the UI, the API response and any exports/printouts.

## 3. Objective
Find calculation mismatches, wrong order of operations, rounding/precision errors, inconsistent totals between screens, and business-rule violations, before they cost money.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- **Never trust the application's own numbers as the expected result.** Compute expected values yourself, with explicit formulas.
- Establish the rules first, from the requirements, settings screens, or by asking. Write down the formula and the rounding mode used. If a rule is unknown, mark the case **Blocked – rule undefined**; do not guess silently.
  - Rounding: HALF_UP, HALF_EVEN or truncation; per line or per total; number of decimals per currency.
  - Order of operations: discount before or after tax; tax-inclusive vs exclusive prices; service charge taxable or not; commission on gross or net.
- Compute in integer minor units or decimal arithmetic. Do not use binary floating point (e.g. 0.1 + 0.2 ≠ 0.3; `1.005 * 100` = 100.4999…). Parse amounts from their **string** form. Example oracle (JavaScript, half-up). **Units:** `discountPct` and `vatPct` are percentages (10 = 10%); `dp` = currency decimals (2 for USD/SAR/AED, 3 for KWD/BHD/OMR, 0 for JPY):
  ```js
  function orderOracle({ price, qty, discountPct = 0, vatPct = 0, dp = 2 }) {
    const toMinor = v => { const [i, f = ''] = String(v).replace('-', '').split('.');
      if (f.length > dp) throw new Error(`${v} has more than ${dp} decimals`);
      return (String(v).startsWith('-') ? -1 : 1) * (Number(i) * 10 ** dp + Number(f.padEnd(dp, '0') || 0)); };
    const halfUp = x => Math.sign(x) * Math.floor(Math.abs(x) + 0.5 + 1e-9);   // x in minor units
    const sub = toMinor(price) * qty;
    const disc = halfUp(sub * discountPct / 100);
    const taxable = sub - disc, vat = halfUp(taxable * vatPct / 100);
    const fmt = m => (m / 10 ** dp).toFixed(dp);
    return { subtotal: fmt(sub), discount: fmt(disc), vat: fmt(vat), total: fmt(taxable + vat) };
  }
  // orderOracle({ price: '45.50', qty: 1, vatPct: 15 })                  -> vat '6.83'  (6.825 is a true half-case: half-up 6.83, truncation 6.82, half-even 6.82)
  // orderOracle({ price: '19.99', qty: 3, discountPct: 10, vatPct: 15 }) -> vat '8.10', total '62.07'
  // orderOracle({ price: '1.005', qty: 1, dp: 3 })                       -> subtotal '1.005' (not 1.00)
  ```
- Choose datasets that expose rounding: values ending in .5 at the third decimal, e.g. 45.50 × 15% VAT = 6.825 → **6.83** (half-up) vs 6.82 (truncation/half-even); 19.99 × 3, 10% discount, 15% VAT → VAT 8.0955 → **8.10** (exposes truncation to 8.09). Also use 0, 1, max quantity, 100% / 0% discount, negative or refund amounts, large values (overflow, thousand separators), and multiple currencies.
- Cover these calculation types: line totals, subtotal, discount (percentage and fixed), coupon stacking, tax/VAT, service charge, shipping, commission/vendor payout, refunds/partial refunds, grand total, percentages/ratios on dashboards, date/time math (durations, due dates, time zones, DST, leap year), quantity/stock decrements, currency conversion and formatting (symbol, decimals, RTL digit placement).
- Compare **every** layer: UI display ↔ API response ↔ persisted record (detail page after refresh) ↔ export/PDF/print ↔ other role's view (e.g. Vendor payout vs Admin commission).
- Each mismatch gets evidence via **qa-screenshot-annotation**, with the red box on the wrong figure and a label like `VAT UI 8.09 ≠ expected 8.10`. Issue type: `AmountMismatch`, `RoundingError`, `PercentMismatch`, `DateCalcError`.
- Excel: update only Actual Result (include both values and the formula), Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence).

## 5. Execution Steps
1. Inventory every computed field per page (use the page inventory from **qa-page-action-coverage** if available).
2. Document the formula, inputs, rounding mode and precision for each field.
3. Design datasets: typical, rounding-sensitive, boundary, zero, max, negative/refund.
4. Compute the expected values independently and record them before executing.
5. Enter the data in the UI; read the displayed values; capture the API request/response for the same operation.
6. Compare field by field (exact string after normalising thousand separators/currency symbols). Any difference is a mismatch, even 0.01.
7. Refresh/re-open the record and compare again; compare exports and cross-role views.
8. Evidence for mismatches → Excel → report.

## 6. Testing Checklist
- [ ] Formula and rounding policy documented per field
- [ ] Subtotal / line totals
- [ ] Discount (%, fixed, max cap, stacking)
- [ ] Tax / VAT (inclusive vs exclusive, per line vs on total)
- [ ] Service charge, shipping, fees
- [ ] Commission / vendor payout / platform fee
- [ ] Grand total and balance due
- [ ] Percentages and ratios (dashboards, progress, conversion)
- [ ] Rounding and decimal precision (half-cases tested)
- [ ] Date/time/duration math, time zones
- [ ] Quantity/stock arithmetic
- [ ] Currency formatting and conversion
- [ ] UI = API = persisted = export = other-role view

## 7. Expected Results
Every displayed, returned, stored and exported figure equals the independently computed expected value at the defined precision, and is consistent across all screens and roles.

## 8. Pass/Fail Criteria
- **Pass**: all fields equal the oracle in every dataset and every layer.
- **Fail**: any field differs (even by one minor unit), or the layers disagree. The actual result must state `field: actual X ≠ expected Y (formula, rounding)` and include evidence.
- **Blocked**: the business rule or rounding policy is undefined, or the data/permission is unavailable (reason required).

## 9. Required Inputs and Outputs
**Inputs**: environment (local/staging/production) + write authorisation; base URL; role/credentials; pages/fields in scope; business rules (tax rate, rounding mode, discount/commission policy, currency precision); datasets (optional, the skill designs them otherwise); Excel path.

**Outputs**:
- `artifacts/reports/calculation-<module>-<YYYYMMDD>.md`: | TC ID | Dataset | Field | Formula | Expected | UI | API | Persisted | Status | Bug ID | Screenshot |
- Excel rows updated; evidence per **qa-screenshot-annotation**
