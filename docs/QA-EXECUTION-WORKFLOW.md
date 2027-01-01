# QA execution workflow

How a QA task moves through the STLC phases: in what order, what runs in parallel, and what runs only under certain conditions. These files hold the normative steps:
- `sqa-coordinator` §5, with its routing and change-type tables;
- `sqa-test-strategy` §4.4 (sequence rules);
- `sqa-agent-coordination` §2 and §6.

**The phases are a reference order, not a checklist.** The coordinator runs only the phases and agents a task needs, and a narrow task enters at the phase it needs.

## 1. Full STLC sequence
```mermaid
flowchart TD
    R([Request]) --> H["Coordinator: classify the mode (testing by default)<br/>hero skill · understand task, ask for missing essentials"]
    H --> P1["01 Strategy<br/>sqa-project-analyst ∥ readiness pre-check<br/>→ sqa-architect: Testing Strategy Report"]
    P1 --> A1{"sqa-manager: plan, capacity,<br/>strategy approval (full cycle)"}
    A1 -->|approved| P2["02 Planning & design<br/>(discovery when no inventory) → sqa-test-planner<br/>→ sqa-test-analyst → sqa-test-data-manager"]
    A1 -->|sent back| P1
    P2 --> L["sqa-lead: tasks, owners, priorities"]
    L --> G3{"03 Readiness gate<br/>sqa-environment-checker"}
    G3 -->|Blocked| B["Report blocker · stop affected tasks"]
    G3 -->|Ready / Partially Ready| X["04 Functional ∥ 05 Specialist execution<br/>per module, within the CPU limit"]
    X --> E["Results path (sqa-agent-coordination §6)<br/>07 triage (unclear causes) → 06 evidence pass 1<br/>→ 07 sqa-bug-reporter → 06 evidence pass 2 → 06 sqa-checker"]
    E --> RR["08 Retests first → regression on the impact scope"]
    RR -->|fix build| X
    RR --> F["09 Coverage audit → final report<br/>→ sqa-lead recommendation → sqa-manager assessment"]
    F --> Out([Final QA report])
    Out --> Mem[("Testing memory (sqa-testing-modes §6)")]
```

| Phase | Entry and exit criteria |
|---|---|
| Every phase | `sqa-quality-gates §6` |
| Readiness (03) | Gates all execution |
| Evidence (06) and Defect triage (07) | Every confirmed finding goes through the Issue Evidence Workflow (`sqa-evidence-integrity §1`) |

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
        s8["Results path in order: pass 2 → sqa-checker → coverage audit → report"]
        s7["sqa-performance-tester: alone on the machine"]
    end
    subgraph par["Parallel within the CPU limit (sqa-cpu-guard)"]
        direction TB
        p1["Context analysis ∥ readiness pre-check"]
        p2["sqa-test-data-manager for existing test cases ∥ sqa-test-analyst"]
        p3["Execution agents on different modules or reserved data"]
        p4["Specialists on different pages"]
        p5["Evidence pass 1 per finding, as findings arrive"]
    end
```
Each agent's own constraint is its **Parallel** line in §3 of its file, collected in [`AGENT-SKILL-MAPPING.md`](AGENT-SKILL-MAPPING.md). The coordinator plans the waves (hero §8) and holds the run-level CPU limit (`sqa-core-rules §8`).

## 3. Conditional execution
The coordinator selects agents in this order:
1. The **mode** (`sqa-testing-modes §1`): Testing Mode unless the user explicitly asked for automation code, its review or its execution. In Testing Mode no automation agent is dispatched.
2. The **Testing Strategy Report**: which methods this feature needs, by risk (strategist §4.1–§4.2).
3. The **routing table** by request: "test a page", "retest bugs", "release go/no-go", ….
4. The **change-type routing table** when the request is about a change.

Only agents that own a selected method are dispatched. The tables give the starting agents, not a cap: a Critical or High feature always gets the minimum depth of its risk level (strategist §4.1).

```mermaid
flowchart TD
    C{What changed?} -->|API only| A["sqa-api-tester<br/>+ integration if a UI uses it<br/>+ security if its auth changed"]
    C -->|UI only| U["sqa-tester → responsive-theme ∥ visual regression<br/>+ cross-browser, accessibility, RTL where touched"]
    C -->|Database / schema| D["sqa-test-data-manager → sqa-database-tester<br/>→ sqa-integration-tester (+ calculation)"]
    C -->|Auth / roles| S["sqa-security-lead → API per-endpoint auth<br/>→ login and role regression"]
    C -->|Business rule / calculation| K["sqa-calculation-tester → sqa-edge-case-tester → regression"]
    C -->|Translations| T["sqa-language-tester"]
    C -->|Framework / shared component| F["broad regression ∥ visual regression ∥ cross-browser"]
    C -->|Fixed bugs| R["sqa-retester first, then the row of what the fix changed"]
    I["sqa-impact-analyst maps the change first"] --> C
```

## 4. Short paths (examples)
| Request | Path |
|---|---|
| Retest one bug | coordinator → sqa-retester → evidence validation → sqa-bug-reporter (status update, when authorised) → report |
| Test one page | (context, readiness) → sqa-tester (+ the specialist the page needs) → Issue Evidence Workflow → report |
| API-only change | sqa-impact-analyst → sqa-api-tester (+ the minimum depth of the feature's risk level, strategist §4.1) → results path → report |
| Security assessment | scope from the user → sqa-security-lead (plan) → sqa-vulnerability-checker → the specialists of the plan → sqa-security-lead (classes, scores) → sqa-checker → report |
| One security question (e.g. "is a secret in the repository?") | the specialist that owns it → sqa-security-lead, when something was found → report |
| Restore test of a backup | sqa-reliability-tester with a separate restore target → report |
| Repeated flaky failures (Automation Review or Execution Mode) | sqa-automation-engineer (run history) → sqa-failure-analyst (flaky diagnosis) → sqa-automation-engineer (stabilisation, when the request includes fixing) (+ sqa-automation-reviewer) |
| Generate Playwright scripts from named test cases (Automation Code Generation Mode) | (sqa-architect when a decision is needed) → sqa-automation-engineer → sqa-automation-reviewer → sqa-automation-engineer (fixes) → summary of the files |
| Run the existing smoke suite (Automation Execution Mode) | sqa-automation-engineer → (sqa-failure-analyst) → Issue Evidence Workflow for app bugs → report → testing memory |
| New project, full cycle | every phase, as in §1 |

## 5. Results path
```mermaid
sequenceDiagram
    participant F as Finding agent
    participant T as sqa-failure-analyst
    participant V as sqa-evidence-checker
    participant B as sqa-bug-reporter
    participant K as sqa-checker
    participant C as sqa-coverage-checker
    participant R as sqa-report-writer
    participant L as sqa-lead
    participant M as sqa-manager
    F->>F: sqa-evidence-integrity §1 steps 1–6 (validate, dedupe, ID, capture, name, upload)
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
    M-->>M: readiness assessment (sqa-quality-gates §5)
```
Small runs skip the steps they do not need (`sqa-agent-coordination §6`).

## 6. Test data lifecycle
**Normative text:** `.claude/rules/sqa-test-data-preservation.md`. The steps and tools are in `sqa-test-data-registry`.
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
