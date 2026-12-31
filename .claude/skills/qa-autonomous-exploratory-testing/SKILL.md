---
name: qa-autonomous-exploratory-testing
description: Use when an application should be explored without (or beyond) predefined test cases - to discover unexpected behaviour, broken user journeys, missing functionality, usability problems, and odd empty or unusual states. Also for "explore the app and find bugs", "test it like a real user", new or undocumented modules, and time-boxed exploratory sessions.
---

# Skill: Autonomous Exploratory Testing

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
Explores the application like a thoughtful real user and a sceptical tester, to find what scripted and systematic testing misses.
- **In scope:** realistic user journeys per role; alternative navigation paths; unexpected behaviour; missing functionality; usability friction; empty, new, full and unusual states; modules beyond the existing test cases.
- **Not in scope (owner):** executing every element on every page systematically → qa-page-action-coverage (this skill uses its inventory as a map when it exists). Designed boundary and interruption scenarios → qa-edge-case-discovery. Measuring coverage → qa-test-coverage-analysis.

## 2. When to activate
- "Explore the app", "find bugs", "test like a user", "smoke it before release".
- New, changed or undocumented modules; few or no test cases.
- Within full application testing, after the page/action inventory and before coverage analysis.

## 3. Required inputs
- Application URL or build, environment, and write authorisation.
- Roles with authorised test accounts.
- The existing issue list and test cases, so you skip known bugs and target unexplored areas.
- The page/action inventory, if qa-page-action-coverage ran. A time box per session (default 30–45 min) and any areas the user wants prioritised.

## 4. Workflow
1. **Recon.** Map the app from its navigation (or reuse the inventory): modules, main journeys per role, and risky areas such as money, permissions, data loss, integrations and recent changes.
2. **Charters.** Write one per session, in the form *Explore `<area>` with `<role / data / resource>` to discover `<risk or information>`*. Order them by risk.
3. **Explore** each charter with the tours that fit it:

   | Tour | What you do |
   |---|---|
   | Journey | Complete real goals end to end per role (sign up → configure → buy/sell → refund) |
   | Data | Take one record through its life: create → use elsewhere → change → delete (when authorised, `test-data-retention §7`), then follow its traces |
   | Money | Every place where a price, fee, tax, discount or payout is shown or computed |
   | Back alley | Rarely used features: settings, exports, imports, bulk actions, help, profile |
   | State | Empty or new account, a full account (many records, long names), expired or suspended items |
   | Alternate path | The same goal through another route: search vs menu, deep link, browser back, keyboard only |
   | Consistency | Similar screens behave the same (filters, dates, currencies, confirmation dialogs) |
   | Error | Invalid URLs, deleted records, missing permissions, a server error forced through interception |
   | Missing feature | A capability that requirements, similar modules or users would expect but is absent |

4. **Verify every action's outcome**, never just "the page loaded": data saved and visible after refresh, correct messages, network status, console errors, and the redirect target.
5. **Session log.** Record actions, observations, questions and suspected bugs as you go, with timestamps.
6. **Triage each suspected bug:**
   1. Reproduce it twice. If the cause is unclear, use qa-failure-root-cause-analysis.
   2. Check for duplicates with qa-issue-management.
   3. Capture evidence and report it through the hero's Issue Evidence Workflow (evidence-rules §1).

   Observations and questions stay separate from bugs.
7. **Debrief.** State what was covered, what was not, and the new charters you recommend.

## 5. Validation rules
- An action counts as executed only if it was triggered and its result was checked.
- A bug is reported only after two reproductions, or as **Intermittent** with the attempt count.
- Every finding is compared against the existing issue list before it is recorded.
- Usability findings name the impact on a user ("cannot find the refund button without help"), not just a preference.

## 6. Dependencies
qa-page-action-coverage (inventory), qa-edge-case-discovery (deep dives on risky flows found here), qa-failure-root-cause-analysis (unclear failures), qa-issue-management (duplicate check), qa-screenshot-annotation (evidence), qa-test-coverage-analysis (receives the session sheets), qa-cpu-resource-guard.

## 7. Output format
`artifacts/reports/exploratory-<YYYYMMDD>.md`, one row per session:
```
| Charter | Area | Role | Duration | Tours used | Actions executed | Bugs (IDs) | Observations | Questions | Not explored | Evidence |
```
Followed by the session logs and the recommended new charters.
Issue types: `Functional`, `Journey`, `MissingFeature`, `Usability`, `UnexpectedState`, `Inconsistency`, `ErrorHandling`.

## 8. Limitations and safety
- No destructive actions (delete, cancel, payout, mass email, payment) without authorisation. On unauthorised environments, open the confirmation dialog, then cancel, and record the action as "confirm-only".
- No production data changes. Use self-created records, registered and kept (`test-data-retention §3`).
- Exploration is not exhaustive. The debrief always lists the unexplored areas.

## 9. Example
Charter: *Explore refunds as a customer and as support staff, to discover money or status errors.*
- **Journey tour:** a customer requests a refund, and support approves it.
  - The customer's order shows "Refunded".
  - The support dashboard still counts it as "Pending" after refresh.
  - Classified `UnexpectedState`, reproduced twice, not in the issue list → reported.
- **Missing feature:** a partial refund is possible in the admin panel but not in the support panel, although the requirements say both roles can do it → reported as `MissingFeature`.
- **Not explored:** refunds paid by gift card, because no test card was available.

## 10. Quality criteria
- Every charter has a log, a verdict and its "not explored" list.
- Every reported bug was reproduced, duplicate-checked and has evidence.
- High-risk areas were explored before low-risk ones.
- No unauthorised destructive action was taken.
