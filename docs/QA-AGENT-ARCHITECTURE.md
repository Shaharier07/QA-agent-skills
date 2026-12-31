# QA agent architecture

The QA system in `.claude/` works like an enterprise QA team under one coordinator. It has three building blocks:

| Block | What it is | Where |
|---|---|---|
| **Agents** (33) | Responsible workers: each owns a part of the STLC and knows what it does, what it does not do, when it hands over and when it asks for approval | `.claude/agents/<phase>/<agent>.md` |
| **Skills** (27) | Reusable capabilities (procedures, checklists, helpers). Several agents share one skill, and no procedure exists twice | `.claude/skills/<skill>/SKILL.md` |
| **Rules** (6 files) | Standards every agent and skill follows: conduct, communication, evidence, quality gates, testing modes and the testing memory, test data retention | `.claude/rules/*.md` |

`.claude/CLAUDE.md` makes any QA session act as the coordinator.

This document describes the architecture. The normative text lives in the rules, agent and skill files it cites. If they differ, those files win.

## 1. Architecture
```mermaid
flowchart TB
    User([User request]) --> Coord{{"qa-orchestration-coordinator<br/>central brain · only dispatcher"}}
    Coord -->|first| Hero["qa-hero-orchestrator<br/>task, context, tools, routing"]
    Hero --> Strat["qa-testing-methodology-strategist<br/>Testing Strategy Report"]
    Strat --> Coord

    subgraph Lead["Leadership"]
        Mgr["qa-manager<br/>process · resources · governance"]
        QL["qa-lead<br/>execution · priorities · quality decisions"]
    end
    Coord <-->|escalations, capacity| Mgr
    Coord <-->|tasks, conflicts, approvals| QL

    subgraph Phases["Agents by STLC phase (dispatched only when the task needs them)"]
        P1["01 Strategy"] --- P2["02 Planning & design"] --- P3["03 Readiness"]
        P4["04 Functional execution"] --- P5["05 Specialist testing"]
        P6["06 Evidence & quality"] --- P7["07 Defect triage"] --- P8["08 Regression & retesting"] --- P9["09 Release readiness"]
    end
    Coord -->|task briefs| Phases
    Phases -->|reports + hand-offs| Coord
    Coord -->|run close| Mem[("Testing memory<br/>project-memory/(project-id)/")]

    Skills[("27 shared skills")] -.preloaded per agent.-> Phases
    Rules[("rules/: universal · communication · evidence · quality gates · testing modes · test data retention")] -.loaded into every session.-> Coord
    Rules -.-> Phases
```

**Principles:**
1. **One dispatcher** (`agent-communication-rules §1`). Only the coordinator starts agents. Every other agent has the Agent tool removed (`disallowedTools: Agent`, or a `tools:` list without it), so agents never call each other and delegation never recurses. They ask through the *Hand-offs* of their output.
2. **Task-driven activation.** The coordinator selects agents from the Testing Strategy Report and its routing tables, never because a description matches words in a request. Agents and phases a task does not need stay inactive.
3. **Skills are capabilities, agents are owners.** Testing procedures live only in skills. An agent file holds the agent's responsibility, boundaries, inputs, workflow, its own rules (§6), outputs and hand-offs.
4. **One home for every rule.** Shared rules are in `.claude/rules/`, agent-specific rules in each agent's §6, procedure rules in each skill. Other files cite them (`evidence-rules §1`) instead of copying them.
5. **Evidence before claims** (`quality-gates.md`). No confirmed bug, Pass, *Complete* or *Ready* without the evidence the gate requires.
6. **Project independence** (`universal-qa-rules §9`):
   - any project type and stack;
   - roles only as the project defines them;
   - tools discovered, never forced.
7. **Testing by default** (`testing-modes §1`). Every request is classified before any task. Testing Mode never writes automation code; the automation agents run only in a mode the user explicitly asked for. Every run that executes tests is saved to the project's testing memory (§6 below).

## 2. Phases and their agents
The folders are listed in `agent-communication-rules §3`. A folder is the agent's home phase, not a mandatory step.

```mermaid
flowchart LR
    subgraph O["orchestration"]
        coord["qa-orchestration-coordinator"]
    end
    subgraph S1["01-strategy"]
        pca["project-context-analyzer"]; ta["test-architect"]; mgr["qa-manager"]; lead["qa-lead"]
    end
    subgraph S2["02-test-planning"]
        plan["qa-test-planning-agent"]; ana["qa-test-analyst"]; data["qa-test-data-agent"]
    end
    subgraph S3["03-readiness"]
        env["qa-environment-readiness-agent"]
    end
    subgraph S4["04-functional-execution"]
        eng["qa-engineer"]; exp["qa-exploratory-testing-agent"]; api["qa-api-testing-agent"]; calc["calculation-logic-agent"]
        integ["react-integration-agent"]; db["qa-database-validation-agent"]; edge["qa-edge-case-agent"]; sdet["sdet-automation-engineer"]
    end
    subgraph S5["05-specialist-testing"]
        sec["qa-security-testing-agent"]; a11y["qa-accessibility-agent"]; xb["qa-cross-browser-agent"]; rt["responsive-theme-agent"]
        rtl["rtl-localization-agent"]; vr["qa-visual-regression-agent"]; perf["qa-performance-agent"]
    end
    subgraph S6["06-evidence-validation"]
        ev["qa-evidence-validation-agent"]; chk["qa-checker"]; acr["automation-code-review-agent"]
    end
    subgraph S7["07-defect-triage"]
        tri["qa-failure-triage-agent"]; bug["bug-reporting-agent"]
    end
    subgraph S8["08-regression-retesting"]
        imp["qa-regression-impact-agent"]; ret["qa-retest-validation-agent"]
    end
    subgraph S9["09-release-readiness"]
        cov["qa-coverage-audit-agent"]; rep["qa-reporting-agent"]
    end
    O --> S1 --> S2 --> S3 --> S4 & S5 --> S6 --> S7 --> S8 --> S9
```

| Phase | Purpose | Typical output |
|---|---|---|
| 01 Strategy | Understand the project; choose methods, risks and gates; frame the QA effort | Project Context Report, Testing Strategy Report, QA plan |
| 02 Planning & design | Plan execution; review requirements; design test cases; prepare data | Test Execution Plan, test cases, data registry |
| 03 Readiness | Confirm that testing can start | Ready / Partially Ready / Blocked |
| 04 Functional execution | Functional, exploratory, API, calculation, integration, storage, edge-case and automated tests | Results with evidence |
| 05 Specialist testing | Security, accessibility, compatibility, responsive and theme, localization, visual, performance | Results with evidence |
| 06 Evidence & quality | Audit evidence; independently re-execute results; review automation code | Evidence audit, verification report |
| 07 Defect triage | Classify unclear failures; register confirmed bugs | Triage report, issue records |
| 08 Regression & retesting | Scope regression from changes; retest fixes | Impact scope, retest verdicts |
| 09 Release readiness | Measure coverage; consolidate; assess readiness | Coverage audit, final QA report, assessment |

## 3. Responsibilities
- **Who owns what:** the ownership matrix in `qa-orchestration-coordinator` is the single source. Each agent's §2 repeats only its own row, with a *Does not do* table naming the owner of each neighbouring task.
- **What each agent needs, produces and hands over:** [`AGENT-SKILL-MAPPING.md`](AGENT-SKILL-MAPPING.md), generated from the agent files.

**Leadership split** (`agent-communication-rules §3`, rules 14 and 16):

| Decision | qa-manager: process, resources, governance | qa-lead: daily execution, priorities, quality decisions |
|---|---|---|
| Objectives, scope, entry and exit criteria (`quality-gates §6`) | approves | proposes |
| Capacity: parallel agents, time boxes | decides | requests |
| Tasks, assignments, priorities | informed | decides |
| Deviations from a task brief | informed when scope or date changes | approves |
| Conflicting findings (result, cause, severity) | escalations only | decides, after qa-checker re-execution |
| Findings without the required evidence | — | sends back |
| Release readiness | assesses and signs off | recommends, gate by gate |
| User authorisations (writes, issue-list updates, security scope…) | never | never: they are asked of the user |

**Overlaps and how they are split** (each agent's *Does not do* list):
- **qa-test-analyst and qa-edge-case-agent:** the analyst designs field-level cases; the edge-case agent executes scenario-level edge cases.
- **qa-api-testing-agent and qa-security-testing-agent:** the API agent checks per-endpoint 401/403; the security agent checks role access, IDOR and escalation.
- **react-integration-agent and qa-database-validation-agent:** the integration agent checks persistence through the app; the database agent checks it in storage, when access is given.
- **calculation-logic-agent and react-integration-agent:** the calculation agent checks that a figure is correct; the integration agent checks that it propagated.
- **qa-failure-triage-agent and sdet-automation-engineer:** the SDET does the first-pass analysis and stabilises tests; triage handles unexplained, bulk and flaky failures.
- **qa-reporting-agent and bug-reporting-agent:** the reporting agent merges report entries; bug reporting owns the issue records.

## 4. Dependencies
```mermaid
flowchart LR
    ctx["Project Context Report"] --> strat["Testing Strategy Report<br/>risk, methods, gates"]
    strat --> plan["Test Execution Plan"]
    plan --> tc["Test cases"] & data["Reserved test data"]
    tc & data --> ready{"Readiness gate"}
    ready --> exec["Execution results<br/>+ evidence per finding"]
    exec --> ev1["Evidence pass 1"] --> issues["Issue records<br/>(one writer)"] --> ev2["Evidence pass 2"]
    exec --> chk["qa-checker verification"]
    exec -->|unclear cause| tri["Triage"] --> issues
    issues --> retest["Retests and regression"]
    ev2 & chk & retest --> cov["Coverage audit"] --> report["Final QA report"] --> assess["Readiness assessment"]
```

**Shared files:** each has one writer (`agent-communication-rules §5` rule 4).
- `artifacts/run-context.md` and `artifacts/run-board.md`: the coordinator.
- The issue list, the bug register and the test-case results: the named writer, by default bug-reporting-agent.
- The exception is the test-data registry `.env.test-data.local`: every agent writes its own entities through one tool that locks the file (`test-data-retention §3`).
- Everyone else writes only their own report and evidence files.

## 5. Discovery constraints (Claude Code)
| Location | Rule | Effect on the layout |
|---|---|---|
| `.claude/agents/` | Scanned recursively; an agent is identified by its `name` | Phase folders are safe; moving an agent between folders changes no reference |
| `.claude/skills/` | Only `.claude/skills/<skill>/SKILL.md` is discovered | Skills stay flat; categories live in `qa-hero-orchestrator` §5 and the mapping |
| `.claude/rules/` | Recursive; files without `paths:` load into every session | Only genuinely global rules belong there; agent-specific rules stay in each agent's §6 |

`python3 scripts/validate_qa_system.py` checks these constraints along with the rest of the structure.

## 6. Modes and the testing memory
**Normative text:** `.claude/rules/testing-modes.md`. The coordinator classifies every request before any task starts. A request that does not explicitly ask for automation code, its review or its execution stays in Testing Mode.
```mermaid
flowchart TD
    Req([Request]) --> C{"Explicitly asks for automation code,<br/>its review or its execution?"}
    C -->|no, or ambiguous| T["Testing Mode (default)<br/>execution and specialist agents<br/>no automation code, scripts, feature files or step definitions"]
    C -->|generate / convert / implement| G["Automation Code Generation Mode<br/>(test-architect when a decision is needed) → sdet-automation-engineer<br/>→ automation-code-review-agent → fixes → summary"]
    C -->|review / debug / improve| V["Automation Review Mode<br/>automation-code-review-agent → sdet-automation-engineer<br/>(only the changes requested)"]
    C -->|run existing scripts| E["Automation Execution Mode<br/>sdet-automation-engineer → triage for unclear failures<br/>(broken scripts reported, not changed)"]
    T --> M[("Testing memory<br/>project-memory/(project-id)/")]
    E --> M
    G -.generated tests run on request.-> M
```
- **Never a request for automation:** test cases in a workbook, an installed framework, an available SDET agent, finished testing, scenarios in the memory, or a recommendation (`testing-modes §1`).
- **The testing memory** (`testing-modes §6`):
  - **Files:** `project-context.md`, `test-execution-history.md` (one record per TC ID, with its history), `known-issues.md`, `regression-history.md` and `testing-observations.md`.
  - **Writer:** the coordinator, at run close, after the review.
  - **Contents:** verified results only and no secrets, with one folder per project.
  - **Reading:** it informs later runs but is never a source of results.
