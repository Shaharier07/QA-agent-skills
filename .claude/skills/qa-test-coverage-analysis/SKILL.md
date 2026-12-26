---
name: qa-test-coverage-analysis
description: Use when someone asks what has and has not been tested - measuring requirement, module, feature, page, action, test-case, role, browser, viewport, theme and language coverage, finding untested features, partially tested workflows and missing negative or edge scenarios, and recommending the next tests. Also before a release decision or at the end of a QA cycle.
---

# Skill: Test Coverage Analysis

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Purpose and scope
Measures how much of the application and its requirements were actually tested, from evidence, and shows the gaps.
- **In scope:** building the inventory of what exists, mapping it to what was executed, computing coverage where the data is reliable, and listing gaps with recommended tests.
- **Not in scope (owner):** discovering and executing every page and action → qa-page-action-coverage (it produces the page and action ledgers this skill reads). Executing the missing tests → the skills it recommends. Release go/no-go → qa-lead's recommendation and qa-manager's assessment, using this skill's results (run by qa-coverage-audit-agent when agents are used).

## 2. When to activate
- "What's untested?", "how much did we cover?", end of a test cycle, before a release decision.
- Within full application testing and complete regression, as the last analysis step.

## 3. Required inputs
Use whatever exists, and list what does not:
- requirements, user stories or acceptance criteria;
- the test-case workbook with execution status;
- the page and action ledgers (qa-page-action-coverage);
- the reports of the other skills run (roles, browsers, viewports, themes, languages, edge cases, exploratory sessions);
- the issue list;
- the hero's execution plan (what was in scope);
- the Testing Strategy Report (qa-testing-methodology-strategist): the selected and excluded methods and the planned coverage checklist, so planned coverage is compared with what was executed.

## 4. Workflow
1. **Inventory**, for each dimension in scope:
   - requirements;
   - modules → features → pages → actions;
   - roles;
   - supported browsers, viewports, themes and languages;
   - scenario types per feature (positive, negative, boundary, edge).
2. **Map** each inventory item to evidence of execution: test cases with a result from *this* run, ledger rows, report rows, exploratory session sheets. An item with no evidence is untested, whatever anyone says.
3. **Classify** each item:
   - **Covered:** executed, with a result and evidence;
   - **Partial:** some steps, roles or variants executed;
   - **Not covered;**
   - **Blocked** (with the reason);
   - **Out of scope** (stated by the plan).
4. **Compute**, only where the inventory is complete enough to be a reliable denominator:
   - Execution % = executed (Pass + Fail) ÷ test cases in scope
   - Pass % = Pass ÷ executed
   - Requirement coverage % = requirements with ≥ 1 executed test ÷ requirements in scope
   - Page coverage % = pages visited ÷ pages discovered; Action coverage % = actions executed or skipped with a reason ÷ actions enumerated
   - Matrix coverage % = executed cells ÷ planned cells (role × module, browser × flow, viewport × page)

   If the denominator is unknown (e.g. no discovery was done), report "unknown – inventory incomplete", not a percentage.
5. **Gaps:**
   - untested features;
   - partial workflows (e.g. create tested, refund not);
   - features with no negative or edge scenarios;
   - roles never used on a module;
   - browsers, viewports, themes or languages missing;
   - requirements with no test case;
   - test cases with no requirement.
6. **Recommend** the next tests for each gap, ordered by risk, each naming the skill that should run it.

## 5. Validation rules
- Never report 100% without evidence. 100% means every item in a **complete** inventory has an executed result with evidence in this run.
- Never count a status copied from an earlier run as executed now.
- Every percentage shows its numerator and denominator (e.g. `42 / 57 = 73.7%`).

## 6. Dependencies
qa-page-action-coverage (ledgers), qa-issue-management and the test-case workbook (execution status), all executing skills' reports, and the qa-hero-orchestrator plan (scope).

## 7. Output format
`artifacts/reports/coverage-<YYYYMMDD>.md`:
```
## Summary
| Dimension | Covered | Partial | Not covered | Blocked | Coverage (n / d = %) | Reliability |
## Module / feature coverage
| Module | Feature | Positive | Negative | Boundary | Edge | Roles | Browsers | Status | Evidence |
## Executed vs unexecuted test cases
| TC ID | Requirement | Status this run | Reason if not executed |
## Gaps and recommended tests
| Priority | Gap | Risk | Recommended test | Skill |
```

## 8. Limitations and safety
- Read-only.
- Coverage of what was **found** is not coverage of what **exists**. When the discovery was partial, say so in every summary line.
- Code coverage (lines and branches) is not measured unless the project provides instrumentation reports. Never estimate it.

## 9. Example
Inventory: 57 test cases in scope, 9 requirements, 3 roles, 4 browsers.
- **Execution:** 42 executed (36 Pass, 6 Fail), 5 Blocked (no payment sandbox), 10 Not Executed.
  - Execution % = 42 / 57 = 73.7%; Pass % = 36 / 42 = 85.7%.
- **Requirements:** R-07 (partial refunds) has no test case → gap, High risk → recommend qa-edge-case-discovery plus a new test case.
- **Browsers:** Safari not covered, because no WebKit was available → Blocked, not Not covered.

## 10. Quality criteria
- Every number is traceable to ledgers, workbook rows or report rows, and every denominator is stated.
- No dimension is reported as covered without evidence.
- Every gap has a recommended test and an owning skill.
- Incomplete inventories are flagged in the summary.
