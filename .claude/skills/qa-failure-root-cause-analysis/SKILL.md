---
name: qa-failure-root-cause-analysis
description: Use when a test, check or application behaviour failed and the cause is not yet proven - before reporting a bug, when an automated test fails, when results are flaky or differ between runs or environments, or when a failure might come from test data, environment, network, browser, a third party or an outdated expectation. Classifies the failure and separates confirmed causes from hypotheses.
---

# Skill: Failure Root-Cause Analysis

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
Determines **why** something failed, so only real application bugs are reported as bugs, and every other failure goes to the right owner.
- **In scope:** reproducing the failure, collecting evidence (console, network, logs, data, environment), classifying it into one of the 9 categories below, and stating the root cause or a hypothesis with a recommended next action.
- **Not in scope (owner):** fixing application code. Recording the issue → qa-issue-management. Retesting fixes → qa-regression-testing.

## 2. When to activate
- Before any failure is reported as a confirmed bug and its cause is not obvious.
- Automated-test failures; flaky results; "works for me" disagreements; failures that appear only in one environment, browser or time window.
- During result consolidation, to separate environment and automation failures from bugs.

## 3. Required inputs
- The failure record: test or step, expected result, actual result, time, environment, build, browser, role, test data, and the automation script and line if any.
- Access to the console and network logs of the run. Application or server logs only if the user provides access. Source code or a code-search tool if available (read-only).
- The relevant requirement or rule, to check whether the expectation itself is right.

## 4. Workflow
1. **Collect** the failure record and its evidence before anything changes: screenshot, console, network (status, timing, failing host), and the data used.
2. **Reproduce** manually, with the same data, role, environment and browser. Make at least two attempts, then change one variable at a time (data, browser, role, environment).
3. **Classify** with these questions, in order. Stop at the first that fits:

   | # | Question | Category |
   |---|---|---|
   | 1 | Does the requirement actually say the observed behaviour is correct? | **Expected application behaviour** (fix the test or expectation) |
   | 2 | Does it pass when done manually but fail in the script (selector, wait, assertion, outdated flow)? | **Automation script failure** |
   | 3 | Is the environment wrong: wrong URL or config, feature flag, service down, deploy in progress, clock, or the machine overloaded (qa-cpu-resource-guard log)? | **Environment / configuration issue** |
   | 4 | Is the data the cause: missing prerequisites, changed by someone else, expired, wrong state? | **Test data issue** |
   | 5 | Do requests fail at the infrastructure level: DNS, TLS, gateway 502/503/504, CORS misconfiguration, timeouts with no app error? | **Network / API failure** |
   | 6 | Does it fail only in some browsers or engines and pass in the reference? | **Browser compatibility issue** |
   | 7 | Is the failing request, script or iframe owned by a third party (payment, maps, CDN, analytics, auth provider)? | **Third-party dependency issue** |
   | 8 | Does it fail only sometimes under identical conditions? Record the failure rate over N runs. | **Intermittent / flaky behaviour** |
   | 9 | Is it reproducible, contrary to the requirement, and explained by none of the above? | **Actual application bug** |

   An application 5xx error with an application error body is category 9 (server-side bug), not 5.
   - **Category 9 needs positive evidence**, such as the wrong value, the failing request or the application error. Ruling out 1–8 is not enough on its own.
   - **Unknown – insufficient evidence:** use this when the failure cannot be reproduced, or when the evidence does not support any category, including 9. It is an outcome, not a tenth category, and never a bug. Record what was tried and which evidence or access would decide it, then hand it back: a re-run with a run count, logs, or access.
4. **Find the cause.** Narrow it down: the first failing request, the first console error, the first wrong value. If source code is available, point to the likely code location.
5. **Confidence:**
   - **Confirmed** means it was reproduced and the causal evidence links cause to effect, e.g. the request returns the wrong value and the UI shows it.
   - **Hypothesis** means it is likely but unproven. Name the evidence that would confirm it.
6. **Next action:** fix the test (owner: whoever maintains the automation, sdet-automation-engineer when agents are used; changed only when the user's request covers it, `testing-modes §4`), report the bug (qa-issue-management), fix or report the environment, provide new data (the failing data stays preserved, `test-data-retention §5`), retry with a run count, or escalate to the owner of the third party.

## 5. Validation rules
- Never classify something as a confirmed application bug without a reproduction and evidence (`quality-gates §1`). Failing tests are not application bugs by default.
- Keep observed facts, inferences and guesses visibly separate.
- One failure gets one primary category. Contributing factors are listed separately.
- A flaky failure is not dismissed. It is reported as Intermittent, with its rate and conditions.

## 6. Dependencies
qa-cpu-resource-guard (load at failure time), qa-cross-browser-testing (browser isolation), qa-performance-testing (timing evidence), qa-issue-management (recording confirmed bugs), qa-screenshot-annotation (evidence).

## 7. Output format
`artifacts/reports/root-cause-<YYYYMMDD>.md`:
```
| Failure (TC / step) | Category | Confirmed / Hypothesis | Root cause or hypothesis | Supporting evidence | Reproduction steps | Next action | Owner |
```
Only rows with category **Actual application bug** and confidence **Confirmed** go to qa-issue-management as bugs. Intermittent bugs go there with their rate. Everything else goes into the run report's *Observations & non-app failures*.

## 8. Limitations and safety
- Read-only investigation: never change application code, configuration or data in shared environments to "prove" a cause without authorisation.
- Mask nothing in logs, network excerpts or screenshots; values stay as recorded (evidence-rules §4, §5).
- If the evidence needed (server logs, a database) is not available, the result stays a Hypothesis. Say what access would confirm it.

## 9. Example
An automated checkout test fails with "Total mismatch: 59.40 ≠ 60.00".
1. Done manually with the same cart, the total is 60.00, so the application is right.
2. The script reads the total before the shipping fee request finishes, which is a timing issue.
3. Verdict: **Automation script failure**, Confirmed (the network log shows the total updating 300 ms after the assertion).
4. Next action: wait for the shipping request in the script. No bug is reported.

## 10. Quality criteria
- Every analysed failure has one category, a confidence level, evidence and a next action.
- No confirmed bug lacks a reproduction.
- Hypotheses say what would confirm them.
- Environment, automation and data failures appear in the report and are not silently dropped.
