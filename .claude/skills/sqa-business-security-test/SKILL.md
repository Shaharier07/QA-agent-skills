---
name: sqa-business-security-test
description: Use when a valid feature could be misused for gain or to skip a rule - skipping workflow steps, changing prices or quantities in a request, repeating or stacking coupons, payment and refund manipulation, duplicate transactions, exceeding limits, self-approval - in checkout, wallet, booking, approval or reward flows on an authorised environment.
---

# Skill: Business Logic Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category business-logic` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows whether someone can use the application's own functions to get what the rules do not allow.
- **In scope:** step skipping, changed prices and amounts, coupons and rewards, payment states, repeated and parallel requests, limits, approvals, abuse across roles. OWASP A06:2025 Insecure Design, API6:2023.
- **Not in scope (owner):** whether the calculated number is right → sqa-calculation-test. Accidental misuse such as a double click or a refresh → sqa-edge-case-test. Plain role access → sqa-permission-test.

The border: this skill asks *"what does somebody gain by breaking the rule on purpose?"*

## 2. When to activate
- Money, stock, points, bookings, quotas, approvals or free trials.
- A new discount, refund, wallet or payment provider.

## 3. Required inputs
- The business rules with their limits, and who may approve what.
- The order of steps and the states of the main entity.
- Sandbox payment data, test coupons, and accounts for each role.

**Preconditions:**
- The payment provider is in sandbox or test mode. Otherwise every payment step is Blocked.
- Stock, coupons and wallets belong to the test and are registered.

## 4. Workflow
1. **Write the rules as promises:** "a coupon works once per customer", "the price comes from the catalogue". A rule nobody can confirm is a Question.
2. **Find the gain** for each promise: pay less, get more, earlier, more often, or approve for oneself.
3. **Skip and reorder steps.** Call the last step without the middle one. Return to an earlier step after paying.
4. **Change values in the request:** price, currency, quantity, fee, recipient, plan. The server uses its own value.
5. **Coupons and rewards:** use twice, in two carts, combined, after expiry, by another customer, and after the item that qualified for it was removed.
6. **Payment states:** a cancelled, failed or expired sandbox payment; a success page opened by hand; a repeated provider notice; an amount that does not match the order.
7. **Repeat and overlap.** Send the same request twice with the same key, then two requests at nearly the same time. Two are enough. More is load.
8. **Limits:** split an amount to stay under an approval limit, and use a limit in two sessions.
9. **Approval:** the requester approves the own request; a role is changed between request and approval.
10. **Check the books.** After each attempt compare order, payment, stock, balance and history, with sqa-calculation-test for the expected numbers.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | The normal flow with one valid coupon | One order, the right amount, one payment |
| Negative | Price changed in the request | Server price is used, or the request is refused |
| Negative | The success page opened without paying | Order stays unpaid |
| Negative | The same coupon in two sessions | Accepted once |
| Negative | The requester approves the own request | Refused |
| Boundary / edge | Quantity 0, −1, decimals, above the stock | Refused; total never below zero |
| Boundary / edge | Discount equal to or above the total | Total as the rule says, never negative |
| Boundary / edge | Two refunds that together exceed the payment | The second is refused |
| Boundary / edge | The price changes between cart and payment | The documented price, with a notice |

## 5. Validation rules
- A finding needs a gain or a broken promise in the stored data. A strange message alone is no finding.
- The expected result comes from a confirmed rule.
- Test each manipulation once and reproduce it once with new data. Do not collect gains.

**Failure classification:** the stored result breaks the rule: **Confirmed Vulnerability**. It looks possible but the sandbox does not allow the last step: **Potential Vulnerability**. The rule is missing or unclear: **Question**, and a **Security Observation** when the gap is risky.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-calculation-test (expected numbers), sqa-edge-case-test (accidental cases), sqa-data-integrity-test (all places that must agree), sqa-risk-score (often likelihood × impact), sqa-test-data-registry.

## 7. Output format
`artifacts/reports/business-logic-<YYYYMMDD>.md`:
```
| Rule (source) | Possible gain | Attempt | Expected | Stored result (order / payment / stock / balance) | Class | Bug ID | Evidence |
```
**Evidence:** request and response as text, the records before and after, and a combined image of the steps.
**Reporting:** describe the gain in one sentence that a business owner understands, such as "a customer gets 20% twice".

## 8. Limitations and safety
- No real payments, and no real customers' orders, stock or coupons.
- Created orders and refunds stay, registered. Tell the coordinator which reports they change.
- Two parallel requests show a gap in many cases, not in all. "Not seen" is not "impossible".

## 9. Example
Rule: one welcome coupon per customer. The tester opens two sessions, applies the coupon in both carts and places both orders.
- **Expected:** the second order is refused or has no discount.
- **Actual:** both orders have the discount, and the coupon shows "used 2 of 1".
- **Class:** Confirmed Vulnerability, A06:2025. Severity by likelihood × impact: 3 × 2 = 6, High.

## 10. Quality criteria
- Every money rule has at least one attempt to break it, or a reason.
- Results were read from the stored records, not from the message on the page.
- Every created order is registered, and named in the report.
