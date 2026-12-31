# QA orchestration guide

How `qa-orchestration-coordinator` runs the team. Its file (`.claude/agents/orchestration/qa-orchestration-coordinator.md`) and `agent-communication-rules` are normative; this guide explains them.

## 1. Starting the coordinator
The coordinator must be the **main session**, because only the main session can start agents.

| Way | When |
|---|---|
| `claude --agent qa-orchestration-coordinator` | A dedicated QA session |
| `"agent": "qa-orchestration-coordinator"` in a project's `.claude/settings.json` | Every session of a QA-only project |
| A normal session in a project with `.claude/CLAUDE.md` | Mixed work: the session acts as the coordinator for QA requests |

If it is started as a subagent, it writes the dispatch list for the main session instead, so dispatch stays one level deep.

## 2. How it works
```mermaid
sequenceDiagram
    actor U as User
    participant C as Coordinator
    participant H as hero + strategist
    participant M as qa-manager
    participant L as qa-lead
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
        C->>C: output gate (quality-gates §1–§3)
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
| 1 | Receive the request | step 1: understand it and classify its mode (`testing-modes §1`); missing essentials asked for once |
| 2 | Understand the project | project-context-analyzer (or the existing report) |
| 3 | Coordinate qa-lead and test-architect | step 2: Testing Strategy Report; qa-lead turns the plan into tasks |
| 4 | Trigger planning and design | qa-test-planning-agent, qa-test-analyst, qa-test-data-agent, as the strategy requires |
| 5 | Check readiness | qa-environment-readiness-agent: the gate before execution |
| 6 | Dispatch execution | steps 5–6: waves and task briefs, chosen from the routing and change-type tables |
| 7 | Collect evidence and results | step 7: track, apply the output gate |
| 8 | Failures to triage | unclear or bulk failures → qa-failure-triage-agent |
| 9 | Bug reporting and RCA | evidence pass 1 → bug-reporting-agent → evidence pass 2 |
| 10 | Regression and retesting | qa-regression-impact-agent, qa-retest-validation-agent, when the request or a fix needs them |
| 11 | Coverage and quality audits | qa-checker, qa-coverage-audit-agent |
| 12 | Final report | qa-reporting-agent → qa-lead review → qa-manager assessment; hero §12 verification; the run saved to the testing memory (`testing-modes §6`) |

## 3. Delegation rules
- **Selection by need** (`agent-communication-rules §1`). An agent is dispatched only when a selected method or route needs it. The run board lists the agents not used, and why.
- **Mode before agents** (`testing-modes §1`):
  - Testing Mode is the default.
  - sdet-automation-engineer and automation-code-review-agent are dispatched only when the user explicitly asked for automation code, its review or its execution.
  - Test cases in a workbook, an installed framework or a recommendation never count as that request.
- **Every dispatch is a task brief:** task ID, mode, goal, scope, inputs, dependencies, output file. Agents know only what the brief and the files contain.
- **One owner per task** (module × test type). Supporting agents join only when the plan names them (rule 1). Two agents run the same check only for a stated validation reason (rule 13).
- **Hand-offs, not calls.** Agents list requests for other agents in their *Hand-offs*, and the coordinator decides whether to dispatch them and when.
- **One writer per shared file** (rule 4). Issue IDs are reserved in blocks per agent in `run-context.md`.

## 4. Failure handling
| Situation | Handling |
|---|---|
| An output breaks a quality gate | It is returned to its agent with the reason, and the task stays Running. A second failure goes to qa-lead (*Ask qa-lead before* line). |
| A task is Blocked | It is re-dispatched only when the blocker clears. A blocker beyond qa-manager's agreed limit goes to qa-manager. |
| A test failed and the cause is unclear | qa-failure-triage-agent classifies it. *Unknown – insufficient evidence* is never a bug. |
| An automated suite failed (an automation mode) | sdet-automation-engineer does the first pass → triage for unexplained or bulk failures → sdet fixes the test when the request includes fixing (otherwise the fix is recommended), or the Issue Evidence Workflow runs for an app bug. |
| Repeated flaky failures (an automation mode) | triage diagnoses the flakiness → sdet stabilises the test when the request includes fixing → automation-code-review-agent reviews the affected scripts. |
| The environment fails mid-run | qa-environment-readiness-agent re-checks. Environment failures are Non-app failures, never bugs. |
| Two agents disagree (result, cause, severity) | qa-lead decides, after a re-execution by qa-checker when the evidence conflicts. Escalations go to qa-manager. The decision is recorded in both reports (rule 14). |
| A tool is missing | The check is Blocked (`universal-qa-rules §9`), never Pass. |
| A Testing Mode output contains automation code | It is returned to its agent (`testing-modes §2`). |
| The test-data registry cannot be written | No test data is created. The tasks that need new data are Blocked (`test-data-retention §3`). |
| Someone asks for a cleanup | The request goes to the user with its dependencies. Without an approval nothing is deleted (`test-data-retention §7`). |
| The testing memory cannot be written | The final report says `Testing memory: NOT SAVED – <reason>` and lists what would have been saved (`testing-modes §6`). |

## 5. Approval checkpoints
```mermaid
flowchart TD
    Q{"Who approves?"} --> U["The user<br/>production writes · issue-list updates · shared settings<br/>security scope · database access · light concurrency · Drive sharing<br/>every deletion of test data<br/>automation modes (explicit request only)"]
    Q --> M["qa-manager<br/>strategy (full cycle) · entry and exit criteria<br/>capacity and time boxes · escalations · release sign-off"]
    Q --> L["qa-lead<br/>tasks and priorities · deviations from a brief<br/>conflicting findings · items 'Awaiting approval (qa-lead)'"]
    A["Agent reaches a checkpoint (rule 16)"] --> S["Stops that item, marks it<br/>'Awaiting approval (qa-lead)', continues with the rest"]
    S --> C["Coordinator routes it"] --> L
    L --> D["Decision dispatched back to the agent"]
```
- **User authorisations:** recorded in `run-context.md` and never granted by qa-lead or qa-manager (`universal-qa-rules §7`).
- **Each agent's own checkpoints:** the *Ask qa-lead before* line in §10 of its file. qa-lead's line is *Escalate to qa-manager*; qa-manager's line is *Ask the user before*.
