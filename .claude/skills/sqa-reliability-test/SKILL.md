---
name: sqa-reliability-test
description: Use when the question is whether an application keeps working over time and through ordinary trouble - repeated runs of one flow, a lost connection, a slow or failing integration, a restart, a stuck job, memory growth in a long session, correct retries and timeouts - without load or stress testing.
---

# Skill: Reliability Testing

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
Shows whether the application gives the same right result again and again, and recovers when something around it fails.
- **In scope:** repeated runs, long sessions of one user, behaviour when a dependency is slow or absent, retries and timeouts, restart of a test service, recovery without double effects.
- **Not in scope (owner):** speed → sqa-performance-test. Interruptions by the user → sqa-edge-case-test. Backups → sqa-backup-recovery-test. Load, stress and endurance under traffic → not done by this team (`sqa-core-rules §7`).

## 2. When to activate
- "It sometimes fails", a flaky core flow, or integrations that go down.
- High-risk flows before a release: payment, sync, import, booking.

## 3. Required inputs
- The flow, its expected result, and how often it must succeed.
- The dependencies, with their documented timeouts and retries.
- Permission for each way of simulating a failure.

**Preconditions:**
- Failures are simulated in the tester's browser, in a mock, or in an environment that the user released for it.
- Nobody else uses that environment for timing or acceptance at the same time.
- Stopping a service or a job needs the user's authorisation for that service.

## 4. Workflow
1. **Define success:** the stored result, not the message.
2. **Repeat.** Run the flow one after the other, 10 times by default, each with new registered data. Record every result and its duration.
3. **Long session.** Work for the documented session time, 30 minutes by default: memory of the page, open connections, growing lists, expired tokens.
4. **Dependency trouble, one at a time,** by intercepting the response: slow, timeout, 500, broken content, no network.
5. **Look at four things:** message to the user, number of retries, state of the data, and recovery when the dependency returns.
6. **Restart,** when authorised: during a running flow, restart the test service or the worker. Afterwards the work is finished, rolled back or clearly marked as failed.
7. **No double effects:** count orders, payments and messages after each retry.
8. **Rate:** successes of runs, with the conditions. Classify each failure with sqa-root-cause.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | 10 runs in a row | 10 equal results |
| Positive | The dependency returns after a failure | Work continues without a new sign-in or a reload, as documented |
| Negative | The dependency answers 500 | Clear message, entered data stays, no half-finished record |
| Negative | No answer at all | Ends at the documented timeout, not never |
| Boundary / edge | The answer arrives just after the timeout | One result, not two |
| Boundary / edge | Restart between payment and confirmation | One payment, and a status that becomes right |
| Boundary / edge | The first run after a long pause | Works, perhaps slower |

## 5. Validation rules
- 10 of 10 is no proof of 99.9%. Give the number, not a promise.
- A failure caused by the test machine is no application failure. Check the resource log.
- Every failed run is kept, with its data. A rerun does not erase it.

**Failure classification:** a wrong or double stored result is a **Confirmed bug** when it can be reproduced. A failure seen once is an **Observation** with its rate. A cause outside the application is a **Non-app failure**.

## 6. Dependencies
sqa-root-cause (cause), sqa-data-integrity-test (state after recovery), sqa-cpu-guard (clean measurements), sqa-test-data-registry (data of every run).

## 7. Output format
`artifacts/reports/reliability-<YYYYMMDD>.md`:
```
| Flow | Runs | Success | Failures (run no., cause) | Slowest / fastest |
| Dependency | Simulated problem | Message | Retries | Data state | Recovery | Status | Bug ID | Evidence |
```
**Evidence:** the run list with times, the network log, the records before and after, a screenshot of the state for the user.
**Reporting:** successes of runs, conditions, and what was not simulated.

## 8. Limitations and safety
- One user, or few. Nothing here says how the system behaves under traffic.
- Production is never disturbed on purpose.
- A mock shows how this application reacts, not how the real partner behaves.

## 9. Example
The shipping service is made to answer after 35 seconds; the documented timeout is 30.
- **Expected:** message after 30 seconds, the order stays "waiting for shipping".
- **Actual:** the message appears, and when the late answer arrives a second shipment is created.
- **Status:** Fail, confirmed bug. Reproduced 3 of 3, data preserved.

## 10. Quality criteria
- Each rate has its number of runs and its conditions.
- After every failure the stored data was checked, not only the page.
- Every simulated failure was removed again.
