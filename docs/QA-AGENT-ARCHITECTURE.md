# QA agent architecture

The QA system in `.claude/` works like an enterprise QA team under one coordinator. It has three building blocks:

| Block | What it is | Where |
|---|---|---|
| **Agents** (33) | Responsible workers: each owns a part of the STLC and knows what it does, what it does not do, when it hands over and when it asks for approval | `.claude/agents/<phase>/<agent>.md` |
| **Skills** (27) | Reusable capabilities (procedures, checklists, helpers). Several agents share one skill, and no procedure exists twice | `.claude/skills/<skill>/SKILL.md` |
| **Rules** (7 files) | Standards every agent and skill follows: conduct, communication, evidence, quality gates, testing modes and the testing memory, test data retention, security testing | `.claude/rules/*.md` |

`.claude/CLAUDE.md` makes any QA session act as the coordinator.

This document describes the architecture. The normative text lives in the rules, agent and skill files it cites. If they differ, those files win.

## 1. Architecture
```mermaid
flowchart TB
    User([User request]) --> Coord{{"sqa-coordinator<br/>central brain · only dispatcher"}}
    Coord -->|first| Hero["sqa-hero<br/>task, context, tools, routing"]
    Hero --> Strat["sqa-test-strategy<br/>Testing Strategy Report"]
    Strat --> Coord

    subgraph Lead["Leadership"]
        Mgr["sqa-manager<br/>process · resources · governance"]
        QL["sqa-lead<br/>execution · priorities · quality decisions"]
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

    Skills[("50 shared skills")] -.preloaded per agent.-> Phases
    Rules[("rules/: universal · communication · evidence · quality gates · testing modes · test data retention · security testing")] -.loaded into every session.-> Coord
    Rules -.-> Phases
```

**Principles:**
1. **One dispatcher** (`sqa-agent-coordination §1`). Only the coordinator starts agents. Every other agent has the Agent tool removed (`disallowedTools: Agent`, or a `tools:` list without it), so agents never call each other and delegation never recurses. They ask through the *Hand-offs* of their output.
2. **Task-driven activation.** The coordinator selects agents from the Testing Strategy Report and its routing tables, never because a description matches words in a request. Agents and phases a task does not need stay inactive.
3. **Skills are capabilities, agents are owners.** Testing procedures live only in skills. An agent file holds the agent's responsibility, boundaries, inputs, workflow, its own rules (§6), outputs and hand-offs.
4. **One home for every rule.** Shared rules are in `.claude/rules/`, agent-specific rules in each agent's §6, procedure rules in each skill. Other files cite them (`sqa-evidence-integrity §1`) instead of copying them.
5. **Evidence before claims** (`sqa-quality-gates.md`). No confirmed bug, Pass, *Complete* or *Ready* without the evidence the gate requires.
6. **Project independence** (`sqa-core-rules §9`):
   - any project type and stack;
   - roles only as the project defines them;
   - tools discovered, never forced.
7. **Testing by default** (`sqa-testing-modes §1`). Every request is classified before any task. Testing Mode never writes automation code; the automation agents run only in a mode the user explicitly asked for. Every run that executes tests is saved to the project's testing memory (§6 below).

## 2. Phases and their agents
The folders are listed in `sqa-agent-coordination §3`. A folder is the agent's home phase, not a mandatory step.

```mermaid
flowchart LR
    subgraph O["orchestration"]
        coord["sqa-coordinator"]
    end
    subgraph S1["01-strategy"]
        pca["sqa-project-analyst"]; ta["sqa-architect"]; mgr["sqa-manager"]; lead["sqa-lead"]
    end
    subgraph S2["02-test-planning"]
        plan["sqa-test-planner"]; ana["sqa-test-analyst"]; data["sqa-test-data-manager"]
    end
    subgraph S3["03-readiness"]
        env["sqa-environment-checker"]
    end
    subgraph S4["04-functional-execution"]
        eng["sqa-tester"]; exp["sqa-exploratory-tester"]; api["sqa-api-tester"]; calc["sqa-calculation-tester"]
        integ["sqa-integration-tester"]; db["sqa-database-tester"]; edge["sqa-edge-case-tester"]; bg["sqa-background-tester"]; sdet["sqa-automation-engineer"]
    end
    subgraph S5["05-specialist-testing"]
        sec["sqa-security-lead (security lead)"]; web["sqa-web-security"]; apis["sqa-api-security"]; biz["sqa-business-security"]
        mob["sqa-mobile-security"]; vuln["sqa-vulnerability-checker"]; rel["sqa-reliability-tester"]; a11y["sqa-accessibility-tester"]; xb["sqa-browser-tester"]; rt["sqa-responsive-tester"]
        rtl["sqa-language-tester"]; vr["sqa-visual-tester"]; perf["sqa-performance-tester"]
    end
    subgraph S6["06-evidence-validation"]
        ev["sqa-evidence-checker"]; chk["sqa-checker"]; acr["sqa-automation-reviewer"]
    end
    subgraph S7["07-defect-triage"]
        tri["sqa-failure-analyst"]; bug["sqa-bug-reporter"]
    end
    subgraph S8["08-regression-retesting"]
        imp["sqa-impact-analyst"]; ret["sqa-retester"]
    end
    subgraph S9["09-release-readiness"]
        cov["sqa-coverage-checker"]; rep["sqa-report-writer"]
    end
    O --> S1 --> S2 --> S3 --> S4 & S5 --> S6 --> S7 --> S8 --> S9
```

| Phase | Purpose | Typical output |
|---|---|---|
| 01 Strategy | Understand the project; choose methods, risks and gates; frame the QA effort | Project Context Report, Testing Strategy Report, QA plan |
| 02 Planning & design | Plan execution; review requirements; design test cases; prepare data | Test Execution Plan, test cases, data registry |
| 03 Readiness | Confirm that testing can start | Ready / Partially Ready / Blocked |
| 04 Functional execution | Functional, exploratory, API, calculation, integration, storage, edge-case, background-process and automated tests | Results with evidence |
| 05 Specialist testing | Security (a lead and five specialists), reliability and recovery, accessibility, compatibility, responsive and theme, localization, visual, performance | Results with evidence |
| 06 Evidence & quality | Audit evidence; independently re-execute results; review automation code | Evidence audit, verification report |
| 07 Defect triage | Classify unclear failures; register confirmed bugs | Triage report, issue records |
| 08 Regression & retesting | Scope regression from changes; retest fixes | Impact scope, retest verdicts |
| 09 Release readiness | Measure coverage; consolidate; assess readiness | Coverage audit, final QA report, assessment |

## 3. Responsibilities
- **Who owns what:** the ownership matrix in `sqa-coordinator` is the single source. Each agent's §2 repeats only its own row, with a *Does not do* table naming the owner of each neighbouring task.
- **What each agent needs, produces and hands over:** [`AGENT-SKILL-MAPPING.md`](AGENT-SKILL-MAPPING.md), generated from the agent files.

**Leadership split** (`sqa-agent-coordination §3`, rules 14 and 16):

| Decision | sqa-manager: process, resources, governance | sqa-lead: daily execution, priorities, quality decisions |
|---|---|---|
| Objectives, scope, entry and exit criteria (`sqa-quality-gates §6`) | approves | proposes |
| Capacity: parallel agents, time boxes | decides | requests |
| Tasks, assignments, priorities | informed | decides |
| Deviations from a task brief | informed when scope or date changes | approves |
| Conflicting findings (result, cause, severity) | escalations only | decides, after sqa-checker re-execution |
| Findings without the required evidence | — | sends back |
| Release readiness | assesses and signs off | recommends, gate by gate |
| User authorisations (writes, issue-list updates, security scope…) | never | never: they are asked of the user |

**Overlaps and how they are split** (each agent's *Does not do* list):
- **sqa-test-analyst and sqa-edge-case-tester:** the analyst designs field-level cases; the edge-case agent executes scenario-level edge cases.
- **sqa-api-tester and sqa-security-lead:** the API agent checks per-endpoint 401/403; the security lead checks role access, IDOR and escalation, and sqa-api-security checks fields, methods and limits.
- **sqa-security-lead and its specialists:** the lead plans, tests sign-in, sessions, roles and tenants, scores and consolidates; each specialist owns its rows of the plan (`sqa-security-scope §7`).
- **sqa-edge-case-tester and sqa-business-security:** accidental misuse against misuse on purpose, for gain.
- **sqa-edge-case-tester and sqa-reliability-tester:** the user interrupts against a service that fails.
- **sqa-database-tester and sqa-reliability-tester:** migration and rows against restoring a backup.
- **sqa-background-tester and sqa-api-tester:** what a job, a message or a webhook does against the format it has.
- **sqa-integration-tester and sqa-database-tester:** the integration agent checks persistence through the app; the database agent checks it in storage, when access is given.
- **sqa-calculation-tester and sqa-integration-tester:** the calculation agent checks that a figure is correct; the integration agent checks that it propagated.
- **sqa-failure-analyst and sqa-automation-engineer:** the SDET does the first-pass analysis and stabilises tests; triage handles unexplained, bulk and flaky failures.
- **sqa-report-writer and sqa-bug-reporter:** the reporting agent merges report entries; bug reporting owns the issue records.

## 4. Dependencies
```mermaid
flowchart LR
    ctx["Project Context Report"] --> strat["Testing Strategy Report<br/>risk, methods, gates"]
    strat --> plan["Test Execution Plan"]
    plan --> tc["Test cases"] & data["Reserved test data"]
    tc & data --> ready{"Readiness gate"}
    ready --> exec["Execution results<br/>+ evidence per finding"]
    exec --> ev1["Evidence pass 1"] --> issues["Issue records<br/>(one writer)"] --> ev2["Evidence pass 2"]
    exec --> chk["sqa-checker verification"]
    exec -->|unclear cause| tri["Triage"] --> issues
    issues --> retest["Retests and regression"]
    ev2 & chk & retest --> cov["Coverage audit"] --> report["Final QA report"] --> assess["Readiness assessment"]
```

**Shared files:** each has one writer (`sqa-agent-coordination §5` rule 4).
- `artifacts/run-context.md`, `artifacts/run-board.md` and `artifacts/security-scope.json`: the coordinator.
- The issue list, the bug register and the test-case results: the named writer, by default sqa-bug-reporter.
- The exception is the test-data registry `.env.test-data.local`: every agent writes its own entities through one tool that locks the file (`sqa-test-data-preservation §3`).
- Everyone else writes only their own report and evidence files.

## 5. Discovery constraints (Claude Code)
| Location | Rule | Effect on the layout |
|---|---|---|
| `.claude/agents/` | Scanned recursively; an agent is identified by its `name` | Phase folders are safe; moving an agent between folders changes no reference |
| `.claude/skills/` | Only `.claude/skills/<skill>/SKILL.md` is discovered | Skills stay flat; categories live in `sqa-hero` §5 and the mapping |
| `.claude/rules/` | Recursive; files without `paths:` load into every session | Only genuinely global rules belong there; agent-specific rules stay in each agent's §6 |

`python3 scripts/validate_qa_system.py` checks these constraints along with the rest of the structure.

## 6. Modes and the testing memory
**Normative text:** `.claude/rules/sqa-testing-modes.md`. The coordinator classifies every request before any task starts. A request that does not explicitly ask for automation code, its review or its execution stays in Testing Mode.
```mermaid
flowchart TD
    Req([Request]) --> C{"Explicitly asks for automation code,<br/>its review or its execution?"}
    C -->|no, or ambiguous| T["Testing Mode (default)<br/>execution and specialist agents<br/>no automation code, scripts, feature files or step definitions"]
    C -->|generate / convert / implement| G["Automation Code Generation Mode<br/>(sqa-architect when a decision is needed) → sqa-automation-engineer<br/>→ sqa-automation-reviewer → fixes → summary"]
    C -->|review / debug / improve| V["Automation Review Mode<br/>sqa-automation-reviewer → sqa-automation-engineer<br/>(only the changes requested)"]
    C -->|run existing scripts| E["Automation Execution Mode<br/>sqa-automation-engineer → triage for unclear failures<br/>(broken scripts reported, not changed)"]
    T --> M[("Testing memory<br/>project-memory/(project-id)/")]
    E --> M
    G -.generated tests run on request.-> M
```
- **Never a request for automation:** test cases in a workbook, an installed framework, an available SDET agent, finished testing, scenarios in the memory, or a recommendation (`sqa-testing-modes §1`).
- **The testing memory** (`sqa-testing-modes §6`):
  - **Files:** `project-context.md`, `test-execution-history.md` (one record per TC ID, with its history), `known-issues.md`, `regression-history.md` and `testing-observations.md`.
  - **Writer:** the coordinator, at run close, after the review.
  - **Contents:** verified results only and no secrets, with one folder per project.
  - **Reading:** it informs later runs but is never a source of results.

## 7. Security testing
**Normative text:** `.claude/rules/sqa-security-scope.md`.
```mermaid
flowchart TD
    U([User: hosts, environment, categories, last day]) --> C["sqa-coordinator<br/>writes the scope file"]
    C --> L["sqa-security-lead (lead)<br/>threat model, security test plan"]
    L -->|plan| C2["sqa-coordinator<br/>starts what the plan names"]
    C2 --> V["sqa-vulnerability-checker<br/>reading only, first"]
    V --> S["lead: sign-in, sessions, access, tenants<br/>web ∥ API ∥ mobile specialists"]
    S --> B["sqa-business-security<br/>on reserved records"]
    B --> L2["lead: classes, CVSS, security section"]
    L2 --> K["sqa-checker<br/>repeats Critical and High"]
    K --> R["final report, part 11"]
    G{{"scope gate before every check<br/>default: deny"}} -.-> V & S & B
```
- **The gate** compares host, port, path, category, date and number of sign-in attempts with the scope file. It sends nothing itself.
- **Classes:** Confirmed Vulnerability, Potential Vulnerability, Security Observation, Not Reproducible, Blocked. A tool's output alone is never more than *potential*.
- **OWASP coverage:** the maps are in sqa-web-security-test §1 (Top 10:2025) and sqa-api-security-test §1 (API Top 10 2023).
