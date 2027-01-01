# QA orchestration guide

How `sqa-coordinator` runs the team. Its file (`.claude/agents/orchestration/sqa-coordinator.md`) and `sqa-agent-coordination` are normative; this guide explains them.

## 1. Starting the coordinator
The coordinator must be the **main session**, because only the main session can start agents.

| Way | When |
|---|---|
| `claude --agent sqa-coordinator` | A dedicated QA session |
| `"agent": "sqa-coordinator"` in a project's `.claude/settings.json` | Every session of a QA-only project |
| A normal session in a project with `.claude/CLAUDE.md` | Mixed work: the session acts as the coordinator for QA requests |

If it is started as a subagent, it writes the dispatch list for the main session instead, so dispatch stays one level deep.

## 2. How it works
```mermaid
sequenceDiagram
    actor U as User
    participant C as Coordinator
    participant H as hero + strategist
    participant M as sqa-manager
    participant L as sqa-lead
    participant A as Agents (by need)
    U->>C: request, URL/build, accounts, authorisations
    C->>C: classify the mode (Testing by default)
    C->>H: understand task, context, tools
    H-->>C: Testing Strategy Report (methods, order, owners)
    C->>M: full cycle: approve strategy, capacity
    M-->>C: approved / sent back
    C->>C: run-context.md (authorisations, ID blocks), run board
    C->>L: plan → tasks, owners, priorities
    L-->>C: task list
    loop waves (sequential vs parallel, CPU limit)
        C->>A: task brief (ID, mode, goal, scope, inputs, dependencies, output file)
        A-->>C: 12-part output + hand-offs
        C->>C: output gate (sqa-quality-gates §1–§3)
        C-->>A: returned when it fails the gate
        C->>A: dispatch hand-offs (triage, evidence validation, bug reporting…)
    end
    C->>L: results for review; conflicts; approvals
    C->>M: escalations; readiness assessment
    Note over C: run close: the run is saved to the testing memory
    C-->>U: final QA report
```

The coordinator's own workflow (its §5) maps to the twelve steps of a QA request:

| # | Step | Coordinator |
|---|---|---|
| 1 | Receive the request | step 1: understand it and classify its mode (`sqa-testing-modes §1`); missing essentials asked for once |
| 2 | Understand the project | sqa-project-analyst (or the existing report) |
| 3 | Coordinate sqa-lead and sqa-architect | step 2: Testing Strategy Report; sqa-lead turns the plan into tasks |
| 4 | Trigger planning and design | sqa-test-planner, sqa-test-analyst, sqa-test-data-manager, as the strategy requires |
| 5 | Check readiness | sqa-environment-checker: the gate before execution |
| 6 | Dispatch execution | steps 5–6: waves and task briefs, chosen from the routing and change-type tables |
| 7 | Collect evidence and results | step 7: track, apply the output gate |
| 8 | Failures to triage | unclear or bulk failures → sqa-failure-analyst |
| 9 | Bug reporting and RCA | evidence pass 1 → sqa-bug-reporter → evidence pass 2 |
| 10 | Regression and retesting | sqa-impact-analyst, sqa-retester, when the request or a fix needs them |
| 11 | Coverage and quality audits | sqa-checker, sqa-coverage-checker |
| 12 | Final report | sqa-report-writer → sqa-lead review → sqa-manager assessment; hero §12 verification; the run saved to the testing memory (`sqa-testing-modes §6`) |

## 3. Delegation rules
- **Selection by need** (`sqa-agent-coordination §1`). An agent is dispatched only when a selected method or route needs it. The run board lists the agents not used, and why.
- **Mode before agents** (`sqa-testing-modes §1`):
  - Testing Mode is the default.
  - sqa-automation-engineer and sqa-automation-reviewer are dispatched only when the user explicitly asked for automation code, its review or its execution.
  - Test cases in a workbook, an installed framework or a recommendation never count as that request.
- **Every dispatch is a task brief:** task ID, mode, goal, scope, inputs, dependencies, output file. Agents know only what the brief and the files contain.
- **One owner per task** (module × test type). Supporting agents join only when the plan names them (rule 1). Two agents run the same check only for a stated validation reason (rule 13).
- **Hand-offs, not calls.** Agents list requests for other agents in their *Hand-offs*, and the coordinator decides whether to dispatch them and when.
- **One writer per shared file** (rule 4). Issue IDs are reserved in blocks per agent in `run-context.md`.

## 4. Failure handling
| Situation | Handling |
|---|---|
| An output breaks a quality gate | It is returned to its agent with the reason, and the task stays Running. A second failure goes to sqa-lead (*Ask sqa-lead before* line). |
| A task is Blocked | It is re-dispatched only when the blocker clears. A blocker beyond sqa-manager's agreed limit goes to sqa-manager. |
| A test failed and the cause is unclear | sqa-failure-analyst classifies it. *Unknown – insufficient evidence* is never a bug. |
| An automated suite failed (an automation mode) | sqa-automation-engineer does the first pass → triage for unexplained or bulk failures → sdet fixes the test when the request includes fixing (otherwise the fix is recommended), or the Issue Evidence Workflow runs for an app bug. |
| Repeated flaky failures (an automation mode) | triage diagnoses the flakiness → sdet stabilises the test when the request includes fixing → sqa-automation-reviewer reviews the affected scripts. |
| The environment fails mid-run | sqa-environment-checker re-checks. Environment failures are Non-app failures, never bugs. |
| Two agents disagree (result, cause, severity) | sqa-lead decides, after a re-execution by sqa-checker when the evidence conflicts. Escalations go to sqa-manager. The decision is recorded in both reports (rule 14). |
| A security check is outside the scope, or there is no scope file | The gate denies it. The check is Blocked, and the user is asked once (`sqa-security-scope §1`). |
| Real data of other people appears in a security check | The agent stops at once, downloads nothing, and the coordinator pauses the other security tasks on that host and tells the user (`sqa-security-scope §2`). |
| A tool is missing | The check is Blocked (`sqa-core-rules §9`), never Pass. |
| A Testing Mode output contains automation code | It is returned to its agent (`sqa-testing-modes §2`). |
| The test-data registry cannot be written | No test data is created. The tasks that need new data are Blocked (`sqa-test-data-preservation §3`). |
| Someone asks for a cleanup | The request goes to the user with its dependencies. Without an approval nothing is deleted (`sqa-test-data-preservation §7`). |
| The testing memory cannot be written | The final report says `Testing memory: NOT SAVED – <reason>` and lists what would have been saved (`sqa-testing-modes §6`). |

## 5. Approval checkpoints
```mermaid
flowchart TD
    Q{"Who approves?"} --> U["The user<br/>production writes · issue-list updates · shared settings<br/>security scope · simulated failures · restore target · online package lookup · database access · light concurrency · Drive sharing<br/>every deletion of test data<br/>automation modes (explicit request only)"]
    Q --> M["sqa-manager<br/>strategy (full cycle) · entry and exit criteria<br/>capacity and time boxes · escalations · release sign-off"]
    Q --> L["sqa-lead<br/>tasks and priorities · deviations from a brief<br/>conflicting findings · items 'Awaiting approval (sqa-lead)'"]
    A["Agent reaches a checkpoint (rule 16)"] --> S["Stops that item, marks it<br/>'Awaiting approval (sqa-lead)', continues with the rest"]
    S --> C["Coordinator routes it"] --> L
    L --> D["Decision dispatched back to the agent"]
```
- **User authorisations:** recorded in `run-context.md` and never granted by sqa-lead or sqa-manager (`sqa-core-rules §7`).
- **Each agent's own checkpoints:** the *Ask sqa-lead before* line in §10 of its file. sqa-lead's line is *Escalate to sqa-manager*; sqa-manager's line is *Ask the user before*.
