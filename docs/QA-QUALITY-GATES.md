# QA quality gates

**Normative text:** `.claude/rules/sqa-quality-gates.md`. This page explains it and cites its sections. If the two differ, the rules file wins.

The principle is that a claim never runs ahead of its evidence. A claim that fails its gate gets the weaker status the gate names; it is never rounded up.

## 1. Gates along the workflow
```mermaid
flowchart LR
    E1["Entry: phase 01<br/>request understood"] --> X1["Exit: Strategy Report<br/>(approved by sqa-manager, full cycle)"]
    X1 --> X2["Exit: plan, test cases,<br/>reserved data"]
    X2 --> G3{"Readiness gate<br/>Ready / Partially Ready"}
    G3 --> Ex["Execution"]
    Ex --> RG{"Result gate §2<br/>executed + actual recorded"}
    Ex --> BG{"Bug gate §1<br/>5 conditions"}
    BG --> EV{"Evidence status<br/>COMPLETED / BLOCKED at step"}
    Ex --> MG{"Mode gate (sqa-testing-modes §2)<br/>no automation code in Testing Mode"}
    RG & EV & MG --> TG{"Task gate §3<br/>Complete / Partial / Blocked"}
    TG --> RLG{"Release gate §5<br/>Ready / Ready with risks / Not ready"}
```

## 2. Entry and exit criteria per phase (`sqa-quality-gates §6`)
| Phase | Entry | Exit |
|---|---|---|
| 01 Strategy | Request understood; missing essentials asked for once | Testing Strategy Report or short form; full cycle approved by sqa-manager |
| 02 Planning & design | The Strategy Report | Plan, test cases without duplicates, data registered and reserved per agent |
| 03 Readiness | Plan and data | *Ready*, or *Partially Ready* with named limits; authorisations recorded; the test-data registry usable |
| 04–05 Execution | Readiness exit | Every assigned item has a valid status; every confirmed finding entered the Issue Evidence Workflow; the data of every failure preserved |
| 06 Evidence & quality | Findings with evidence | Evidence pass 1 done; sqa-checker's sample re-executed |
| 07 Defect triage | Validated findings | Unclear causes triaged; every confirmed bug registered with its evidence status |
| 08 Regression & retesting | A fix build or a change | Retest verdicts; regression scope executed |
| 09 Release readiness | Earlier phases exited, or their gaps named | The release assessment |

- **Entry not met:** the phase does not start, and the coordinator reports the blocker.
- **Exit not met:** the phase ends *Partial* or *Blocked*, with the open items listed.

## 3. Confirmed bug (`sqa-quality-gates §1`)
A finding is a **Confirmed bug** only when all five conditions hold:
1. **Reproduced** in this run, with the steps.
2. **Expected result from a stated source:** a requirement, a rule, the specification, or consistent behaviour elsewhere.
3. **Cause classified as the application.**
4. **Duplicate check done.**
5. **Evidence on disk,** with an evidence status. Every screenshot passes the quality check of `sqa-evidence-integrity §5`: nothing blurred, masked, hidden, covered or cropped. The test data behind it is preserved and linked (`sqa-test-data-preservation §5`).

Otherwise the finding is one of these:
- an *Observation*, naming what it still needs;
- a *Question*, when there is no expected-result source;
- a *Non-app failure* (environment, data, automation, network, configuration, third party).

Minimum bug content is listed in `sqa-evidence-integrity §3`: steps, expected and actual results, environment, logs and screenshots, severity and priority, reproducibility.

**Security findings** pass a stricter gate (`sqa-security-scope §4`): an observed effect, a control case, a fresh session, a source, and for Critical and High the repetition by sqa-checker. Their classes and scores are in `sqa-security-scope §3` and `sqa-security-scope §5`.

## 4. Test result (`sqa-quality-gates §2`)
| Status | Requires |
|---|---|
| Pass | Executed in this run; the actual result recorded next to the expected one |
| Fail | The same, plus a confirmed bug or an existing issue ID. When the cause is unclear, it stays Fail and goes to triage |
| Blocked | The blocker named, e.g. a missing tool for a check that applies |
| Not Executed | The reason, e.g. out of scope or cut by the time box |
| N/A | The reason, e.g. the check does not apply to the platform (`sqa-core-rules §9`) |

Results are never copied from earlier runs or inferred from similar checks.

## 5. Task completion (`sqa-quality-gates §3`)
A task is **Complete** only when:
- every item meets §4;
- every confirmed bug meets §3 with an evidence status;
- all 12 output parts are present;
- every coverage figure has its denominator;
- every entity it created is registered, the data of every failure is preserved, and nothing was deleted without an approval (`sqa-test-data-preservation`).

Otherwise the task is **Partial** or **Blocked**, with the open items listed. "Testing is complete" is said to the user only under the same conditions.

## 6. Release readiness (`sqa-quality-gates §5`)
```mermaid
flowchart TD
    S{"Evidence present?<br/>results · open issues · coverage with denominators · exclusions"} -->|missing| NR1["Not ready, or Ready with risks naming the gap<br/>(never Ready)"]
    S -->|present| C1{"Open Critical bug, or a core flow<br/>failed / blocked / not tested?"}
    C1 -->|yes| NR["Not ready"]
    C1 -->|no| C2{"Open High bugs, coverage gaps<br/>or untested areas?"}
    C2 -->|yes| RWR["Ready with risks<br/>each risk and its impact named"]
    C2 -->|no| RD["Ready"]
```
- **Which gates apply:** the project's own gates (sqa-architect) when they exist; otherwise these defaults, labelled as defaults.
- **Who decides:** sqa-lead recommends gate by gate, and sqa-manager assesses and signs off.

## 7. Who enforces (`sqa-quality-gates §4`)
| Check | By |
|---|---|
| Its own claims, before reporting | Every agent and skill |
| Output gate: a non-compliant output goes back to its agent, and the task stays Running | sqa-coordinator |
| No automation code in a Testing Mode output; the run saved to the testing memory, or the report says why not (`sqa-testing-modes §2`, `sqa-testing-modes §6`) | sqa-coordinator |
| Test data registered, preserved and not deleted; no credential written out (`sqa-test-data-preservation`) | sqa-coordinator, sqa-evidence-checker |
| Evidence files, links and records; the screenshot preservation check (`sqa-evidence-integrity §5`) | sqa-evidence-checker (passes 1 and 2) |
| Independent re-execution | sqa-checker |
| Unsupported findings sent back; conflicting findings decided | sqa-lead (escalations: sqa-manager) |
| The final report | `sqa-hero` §12 |
