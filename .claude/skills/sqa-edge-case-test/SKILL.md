---
name: sqa-edge-case-test
description: Use when looking for unusual or overlooked scenarios that existing test cases miss - boundary and extreme values, empty/null data, odd input combinations, repeated actions and double submits, refresh or back/forward mid-flow, network loss during saves, invalid state transitions, time and date edge cases, and business-rule corner cases. Also for "what did we miss", risk deep dives on critical flows, and "make sure it can't break".
---

# Skill: Edge-Case Discovery

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Derives scenarios from the application's **actual business rules** that the existing test cases do not cover, executes them, and reports the results.
- **In scope:** scenario-level boundaries, empty/null and extreme data, unusual combinations, repetition and duplicate submission, refresh/navigation/network interruptions, invalid state transitions, time and date edges, and business-rule corner cases.
- **Not in scope (owner):** standard per-field equivalence classes and boundary values from the test cases → sqa-functional-test. Concurrency between users → sqa-data-integrity-test. Free exploration → sqa-exploratory-test. Misuse on purpose, for gain → sqa-business-security-test. Repeated runs and failing services → sqa-reliability-test.

## 2. When to activate
- Critical or money flows (checkout, payment, refunds, payouts, stock, bookings); wizards and multi-step flows; state machines (order or ticket statuses).
- "What did we miss?"; after a bug escaped to production; within full application testing on the high-risk flows.

## 3. Required inputs
- Business rules: requirements, acceptance criteria, help docs, settings screens, or the user. **Do not invent rules.** A rule you only inferred from the UI is labelled *inferred*.
- The existing test cases and issue list, so you skip scenarios that are already covered or reported.
- Environment, test accounts, write authorisation, and the flows in scope.

## 4. Workflow
1. **Model the flow:** its inputs with their ranges, the entity's states and allowed transitions, the steps of the flow, and the business rules (limits, eligibility, pricing, quotas, deadlines).
2. **Generate candidates** from the heuristics below, applying only those that fit the model:

   | Heuristic | Examples |
   |---|---|
   | Boundaries | min, max, ±1, exactly at a limit (stock = order quantity, a coupon on its last valid day) |
   | Numbers | zero, negative, decimals beyond the supported precision, very large values, rounding at .5 |
   | Empty/null | empty cart or list, optional fields missing, null values in an API response, a deleted referenced record |
   | Combinations | rules that interact: discount + coupon + free shipping, filters that exclude each other, every option selected at once |
   | Repetition | double-click submit, applying the same coupon twice, resubmitting after back, reopening a completed step |
   | Refresh | reload during payment, wizard step 3, or file upload |
   | Navigation | back/forward mid-flow, a deep link into a middle step, two tabs on the same flow, closing and returning |
   | Network | offline or timeout during save (browser emulation or request interception), a slow network on submit |
   | State transitions | invalid moves, e.g. cancel a delivered order, edit after approval, pay an expired invoice, approve twice; try them through the UI and by replaying the request |
   | Time | time zones, DST changes, end of month or year, leap day, expiry exactly at midnight |

3. **Filter for relevance.** Every scenario must cite the rule or risk it targets. Drop scenarios with no rule behind them. Drop scenarios already covered by an existing test case or issue (record them as "skipped – existing").
4. **Prioritise** by risk: money, data loss, permissions and legal impact first.
5. **Execute** each scenario and verify the outcome by its effect, not just the message: the number of records created, the totals, the final state, and what other roles see.
6. **Report** each failure through the Issue Evidence Workflow (sqa-evidence-integrity §1). Propose genuinely new scenarios as new test cases, but add them to the test-case workbook only if the user asks.

## 5. Validation rules
- The expected result comes from a stated rule. If no rule defines it, the result is a **Question** for the user, not a Fail.
- Duplicate-submission and interruption cases are judged by the data. One click, one record, unless the rules say otherwise.
- Re-run a failing scenario once before reporting it. If it fails only sometimes, record the attempt count.

## 6. Dependencies
sqa-functional-test (per-field techniques), sqa-calculation-test (expected numbers), sqa-data-integrity-test (effects in other views), sqa-root-cause (unclear failures), sqa-issue-tracking (duplicate check), sqa-screenshot (evidence).

## 7. Output format
`artifacts/reports/edge-cases-<YYYYMMDD>.md`:
```
| Scenario ID | Flow | Rule / risk | Heuristic | Scenario | Steps | Expected (rule) | Actual | Status | New TC? | Bug ID | Evidence |
```
Plus the scenarios skipped as existing (with the TC or issue ID), and the open questions about rules.
Issue types: `Boundary`, `EmptyNull`, `Combination`, `DuplicateSubmit`, `InterruptedFlow`, `NetworkFailure`, `InvalidTransition`, `TimeEdge`, `BusinessRule`.

## 8. Limitations and safety
- Writes only on authorised environments, with self-created records, registered and kept (`sqa-test-data-preservation §3`). Restore changed shared settings.
- Never test payment edge cases with real payment methods. Use sandbox or test cards only, or mark the case Blocked.
- Network and interruption tests affect only your own browser session, never the server or other users.

## 9. Example
Rule: "a coupon can be used once per customer".
- **Scenario E-07:** double-click "Place order" with the coupon applied.
  - Expected: one order, coupon used once.
  - Actual: two orders, each discounted.
  - Status: Fail, `DuplicateSubmit`.
- **Scenario E-08:** reload the payment step after the coupon was applied.
  - Actual: the coupon is still applied and the total is unchanged.
  - Status: Pass.
- **Scenario E-09:** apply the coupon to an order whose total is 0.
  - No rule defines this, so it is logged as a Question for the user, not a Fail.

## 10. Quality criteria
- Every executed scenario cites its rule or risk; none duplicates an existing test case.
- High-risk flows were covered first.
- Results were judged by data effects.
- Open rule questions were listed rather than guessed.
