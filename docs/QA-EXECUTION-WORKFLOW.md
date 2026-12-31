# QA execution workflow

How a QA task moves through the STLC phases: in what order, what runs in parallel, and what runs only under certain conditions. These files hold the normative steps:
- `qa-orchestration-coordinator` §5, with its routing and change-type tables;
- `qa-testing-methodology-strategist` §4.4 (sequence rules);
- `agent-communication-rules` §2 and §6.

**The phases are a reference order, not a checklist.** The coordinator runs only the phases and agents a task needs, and a narrow task enters at the phase it needs.

## 1. Full STLC sequence
```mermaid
flowchart TD
    R([Request]) --> H["Coordinator: classify the mode (testing by default)<br/>hero skill · understand task, ask for missing essentials"]
    H --> P1["01 Strategy<br/>project-context-analyzer ∥ readiness pre-check<br/>→ test-architect: Testing Strategy Report"]
    P1 --> A1{"qa-manager: plan, capacity,<br/>strategy approval (full cycle)"}
    A1 -->|approved| P2["02 Planning & design<br/>(discovery when no inventory) → qa-test-planning-agent<br/>→ qa-test-analyst → qa-test-data-agent"]
    A1 -->|sent back| P1
    P2 --> L["qa-lead: tasks, owners, priorities"]
    L --> G3{"03 Readiness gate<br/>qa-environment-readiness-agent"}
    G3 -->|Blocked| B["Report blocker · stop affected tasks"]
    G3 -->|Ready / Partially Ready| X["04 Functional ∥ 05 Specialist execution<br/>per module, within the CPU limit"]
    X --> E["Results path (agent-communication-rules §6)<br/>07 triage (unclear causes) → 06 evidence pass 1<br/>→ 07 bug-reporting-agent → 06 evidence pass 2 → 06 qa-checker"]
    E --> RR["08 Retests first → regression on the impact scope"]
    RR -->|fix build| X
    RR --> F["09 Coverage audit → final report<br/>→ qa-lead recommendation → qa-manager assessment"]
    F --> Out([Final QA report])
    Out --> Mem[("Testing memory (testing-modes §6)")]
```

| Phase | Entry and exit criteria |
|---|---|
| Every phase | `quality-gates §6` |
| Readiness (03) | Gates all execution |
| Evidence (06) and Defect triage (07) | Every confirmed finding goes through the Issue Evidence Workflow (`evidence-rules §1`) |

## 2. Sequential vs parallel
```mermaid
flowchart LR
    subgraph seq["Always sequential"]
        direction TB
        s1["Strategy → plan → test cases"] --> s2["Readiness before execution"]
        s3["Tests that change shared settings"]
        s4["DB before/after queries around the action"]
        s5["Issue-list writes (one writer)"]
        s6["Retests before regression"]
        s8["Results path in order: pass 2 → qa-checker → coverage audit → report"]
        s7["qa-performance-agent: alone on the machine"]
    end
    subgraph par["Parallel within the CPU limit (qa-cpu-resource-guard)"]
        direction TB
        p1["Context analysis ∥ readiness pre-check"]
        p2["qa-test-data-agent for existing test cases ∥ qa-test-analyst"]
        p3["Execution agents on different modules or reserved data"]
        p4["Specialists on different pages"]
        p5["Evidence pass 1 per finding, as findings arrive"]
    end
```
Each agent's own constraint is its **Parallel** line in §3 of its file, collected in [`AGENT-SKILL-MAPPING.md`](AGENT-SKILL-MAPPING.md). The coordinator plans the waves (hero §8) and holds the run-level CPU limit (`universal-qa-rules §8`).

## 3. Conditional execution
The coordinator selects agents in this order:
1. The **mode** (`testing-modes §1`): Testing Mode unless the user explicitly asked for automation code, its review or its execution. In Testing Mode no automation agent is dispatched.
2. The **Testing Strategy Report**: which methods this feature needs, by risk (strategist §4.1–§4.2).
3. The **routing table** by request: "test a page", "retest bugs", "release go/no-go", ….
4. The **change-type routing table** when the request is about a change.

Only agents that own a selected method are dispatched. The tables give the starting agents, not a cap: a Critical or High feature always gets the minimum depth of its risk level (strategist §4.1).

```mermaid
flowchart TD
    C{What changed?} -->|API only| A["qa-api-testing-agent<br/>+ integration if a UI uses it<br/>+ security if its auth changed"]
    C -->|UI only| U["qa-engineer → responsive-theme ∥ visual regression<br/>+ cross-browser, accessibility, RTL where touched"]
    C -->|Database / schema| D["qa-test-data-agent → qa-database-validation-agent<br/>→ react-integration-agent (+ calculation)"]
    C -->|Auth / roles| S["qa-security-testing-agent → API per-endpoint auth<br/>→ login and role regression"]
    C -->|Business rule / calculation| K["calculation-logic-agent → qa-edge-case-agent → regression"]
    C -->|Translations| T["rtl-localization-agent"]
    C -->|Framework / shared component| F["broad regression ∥ visual regression ∥ cross-browser"]
    C -->|Fixed bugs| R["qa-retest-validation-agent first, then the row of what the fix changed"]
    I["qa-regression-impact-agent maps the change first"] --> C
```

## 4. Short paths (examples)
| Request | Path |
|---|---|
| Retest one bug | coordinator → qa-retest-validation-agent → evidence validation → bug-reporting-agent (status update, when authorised) → report |
| Test one page | (context, readiness) → qa-engineer (+ the specialist the page needs) → Issue Evidence Workflow → report |
| API-only change | qa-regression-impact-agent → qa-api-testing-agent (+ the minimum depth of the feature's risk level, strategist §4.1) → results path → report |
| Repeated flaky failures (Automation Review or Execution Mode) | sdet-automation-engineer (run history) → qa-failure-triage-agent (flaky diagnosis) → sdet-automation-engineer (stabilisation, when the request includes fixing) (+ automation-code-review-agent) |
| Generate Playwright scripts from named test cases (Automation Code Generation Mode) | (test-architect when a decision is needed) → sdet-automation-engineer → automation-code-review-agent → sdet-automation-engineer (fixes) → summary of the files |
| Run the existing smoke suite (Automation Execution Mode) | sdet-automation-engineer → (qa-failure-triage-agent) → Issue Evidence Workflow for app bugs → report → testing memory |
| New project, full cycle | every phase, as in §1 |

## 5. Results path
```mermaid
sequenceDiagram
    participant F as Finding agent
    participant T as qa-failure-triage-agent
    participant V as qa-evidence-validation-agent
    participant B as bug-reporting-agent
    participant K as qa-checker
    participant C as qa-coverage-audit-agent
    participant R as qa-reporting-agent
    participant L as qa-lead
    participant M as qa-manager
    F->>F: evidence-rules §1 steps 1–6 (validate, dedupe, ID, capture, name, upload)
    F-->>T: only when the cause is unclear
    T-->>V: app bug confirmed
    F->>V: pass 1: files, relevance, names, Drive
    V->>B: steps 7–8: records, Reference links
    B->>V: pass 2: records, Reference cells
    V->>K: verified findings
    K->>C: re-executed sample, Fails, Critical/High
    C->>R: coverage with denominators
    R->>L: final report, developer handover
    L->>M: review, readiness recommendation
    M-->>M: readiness assessment (quality-gates §5)
```
Small runs skip the steps they do not need (`agent-communication-rules §6`).

## 6. Test data lifecycle
**Normative text:** `.claude/rules/test-data-retention.md`. The steps and tools are in `qa-test-data-preservation`.
```mermaid
flowchart TD
    I["Coordinator: init the registry"] -->|not usable| Stop["Create no data · Blocked"]
    I --> L["Look in the registry"] -->|a free entity fits| Rs["Reserve and reuse it"] --> X
    L -->|nothing fits| C["Register → create in the app →<br/>read the real ID back · ACTIVE"] --> X["Run the test"]
    X -->|Pass| K["Kept · ACTIVE"]
    X -->|Fail| F["FAILED_TEST_DATA →<br/>PRESERVED_FOR_REPRODUCTION<br/>with every related entity"]
    F --> D["Evidence, reproduction summary,<br/>linked to the defect"] --> T["Triage, retest on the same data"]
    T -->|Fixed, or no defect| K
    T -->|still open| F
    K -.->|only when someone asks| Q["PENDING_APPROVAL_FOR_DELETION<br/>dependencies checked"]
    Q -->|no approval| K
    Q -->|a person approves| Ap["APPROVED_FOR_DELETION<br/>checked again, deleted in the app"] --> Z["DELETED_WITH_AUDIT<br/>the entry stays"]
```
