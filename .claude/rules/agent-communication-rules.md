# Agent communication rules

These rules cover how the agents in `.claude/agents/` are activated, work together, hand work over and report. The hierarchy, the ownership matrix and agent routing live in `qa-orchestration-coordinator`. Other files cite a section here as `agent-communication-rules §<n>`.

## 1. Activation and dispatch
- **Only the coordinator dispatches.** qa-orchestration-coordinator is the only agent that starts agents. It runs as the main session in one of three ways:
  - `claude --agent qa-orchestration-coordinator`;
  - the `"agent": "qa-orchestration-coordinator"` setting in a project's `.claude/settings.json`;
  - a main session that follows `.claude/CLAUDE.md`.
- **A main session doing QA work acts as the coordinator.** It reads `.claude/agents/orchestration/qa-orchestration-coordinator.md` and follows it, starting with qa-hero-orchestrator. It does not auto-delegate to agents by their descriptions.
- **Activation is task-driven.** An agent starts only when the Testing Strategy Report (qa-testing-methodology-strategist) and the coordinator's routing table need its speciality for this task. It never starts because its description matches words in a request, or simply because it exists. Agents that are not needed stay inactive. The mode comes first (`testing-modes §1`): sdet-automation-engineer and automation-code-review-agent are dispatched only in an automation mode the user explicitly asked for.
- **Every activation is a task brief** (coordinator §5 step 6): task ID, mode, goal, scope, inputs, dependencies, output file.
- **Without a brief:** an agent started directly by a user, with no brief, works only within its own scope. It writes its standard output and lists hand-offs instead of acting outside its scope. It saves its run to the testing memory itself, or reports it as not saved (`testing-modes §6`).
- **Agents do not start agents.** Every agent except the coordinator has no Agent tool: `disallowedTools: Agent`, or a `tools:` list without it. Work for another agent is requested in *Hand-offs*, and the coordinator dispatches it. The one exception is qa-checker in system-validation mode, run as the main session.
- **No recursive delegation:** agents are dispatched one level below the coordinator, never deeper.

## 2. Communication workflow (reference, not a fixed sequence)
```
User request
  ▼
qa-orchestration-coordinator   mode (testing by default) → hero skill → Testing Strategy Report → routing table → only the agents this task needs
  │   (all dispatch goes through here; agents talk to each other only through reports and hand-offs)
  │   Leadership: qa-manager (process, resources, governance) · qa-lead (tasks, priorities, quality decisions, approvals)
  ├─ 01 Strategy             project-context-analyzer ∥ qa-environment-readiness-agent (pre-check) → test-architect
  │                          (strategy, risk, gates) → qa-manager (plan, capacity, strategy approval, full cycles)
  ├─ 02 Planning & design    (qa-exploratory-testing-agent discovery, when no page inventory exists) → qa-test-planning-agent
  │                          → qa-test-analyst (requirement review, test cases) → qa-test-data-agent → qa-lead (tasks)
  ├─ 03 Readiness            qa-environment-readiness-agent (gate: environment, data, authorisations)
  ├─ 04 Functional           qa-engineer · qa-exploratory-testing-agent · qa-api-testing-agent · calculation-logic-agent
  │                          · react-integration-agent · qa-database-validation-agent · qa-edge-case-agent · sdet-automation-engineer (automation modes only)
  ├─ 05 Specialist           security · accessibility · cross-browser · responsive & theme · RTL & localization
  │                          · visual regression · performance (alone on the machine)
  ├─ 06 Evidence & quality   qa-evidence-validation-agent (pass 1) · qa-checker · automation-code-review-agent (automation modes only)
  ├─ 07 Defect triage        qa-failure-triage-agent (unclear causes) → bug-reporting-agent → evidence validation (pass 2)
  ├─ 08 Regression & retest  qa-regression-impact-agent → qa-retest-validation-agent (retests first) → regression on the scope
  └─ 09 Release readiness    qa-coverage-audit-agent → qa-reporting-agent → qa-lead (recommendation) → qa-manager (assessment)
  ▼
Final QA report → testing memory (testing-modes §6)
```
The diagram groups agents by phase. The results path itself runs in the order of §6 across phases 06–09: triage, evidence pass 1, bug reporting, evidence pass 2, qa-checker, coverage audit, report.

Small tasks use a short path. For example, a single retest goes coordinator → qa-retest-validation-agent → evidence validation → bug-reporting-agent (status update, when authorised) → report. The results path in order: §6.

## 3. Phases (agent folders)
The agents live in phase folders under `.claude/agents/`.
- **A folder is an agent's home phase, not a mandatory step.** The coordinator runs only the phases and agents a task needs (§1).
- **An agent works in another phase when a task needs it:** e.g. qa-lead plans in phase 01 and reviews in phase 09.
- **When a phase may start and end:** `quality-gates §6`.

| Folder | Phase | Agents |
|---|---|---|
| `orchestration/` | Orchestration | qa-orchestration-coordinator |
| `01-strategy/` | Project understanding & QA strategy | project-context-analyzer, test-architect, qa-manager, qa-lead |
| `02-test-planning/` | Test planning & design | qa-test-planning-agent, qa-test-analyst, qa-test-data-agent |
| `03-readiness/` | Environment & test readiness | qa-environment-readiness-agent |
| `04-functional-execution/` | Functional execution | qa-engineer, qa-exploratory-testing-agent, qa-api-testing-agent, calculation-logic-agent, react-integration-agent, qa-database-validation-agent, qa-edge-case-agent, sdet-automation-engineer |
| `05-specialist-testing/` | Specialist testing | qa-security-testing-agent, qa-accessibility-agent, qa-cross-browser-agent, responsive-theme-agent, rtl-localization-agent, qa-visual-regression-agent, qa-performance-agent |
| `06-evidence-validation/` | Evidence & quality validation | qa-evidence-validation-agent, qa-checker, automation-code-review-agent |
| `07-defect-triage/` | Defect triage & RCA | qa-failure-triage-agent, bug-reporting-agent |
| `08-regression-retesting/` | Regression & retesting | qa-regression-impact-agent, qa-retest-validation-agent |
| `09-release-readiness/` | Final QA audit & release readiness | qa-coverage-audit-agent, qa-reporting-agent |

**Leadership split:**
- **qa-manager:** process, resources and governance. It covers objectives, scope, entry and exit criteria, capacity, escalations and the release sign-off.
- **qa-lead:** daily execution. It covers tasks, priorities, quality decisions and approvals (rules 14 and 16).

## 4. Before starting
- Read `artifacts/run-context.md` (including the mode), the Project Context Report, the plan and the project's testing memory (`testing-modes §6`) when they exist. Do not rediscover what is already known, and never take a result from the memory.
- Do not duplicate existing test cases, issues, datasets or automation (`qa-hero-orchestrator` §2, `universal-qa-rules §5`).
- Read the full SKILL.md of each skill you use.

## 5. Team rules
1. **One primary owner per task** (module × test type), taken from the plan. Supporting agents join only when the task needs their speciality, named in the plan.
2. **Stay in your lane.** A problem outside your ownership is an observation handed to its owner (your *Does not do* list), not tested in depth.
3. **Hand-offs, not calls** (§1). Ask for another agent's work in the *Hand-offs* of your output.
4. **Shared files have one writer** (`qa-hero-orchestrator` §8):
   - `run-context.md` and the run board → the coordinator;
   - the issue workbook, the test-case workbook and the bug register → the named writer (default bug-reporting-agent);
   - the testing memory → the coordinator, at run close (`testing-modes §6`).
   - the test-data registry is the exception: every agent writes its own entities, only through the registry tool, which locks the file (`test-data-retention §3`).
   - Everyone else writes only their own report file and their own evidence files.
5. **Test data:** use the datasets reserved for you by qa-test-data-agent. Never change another agent's data. Register what you create, preserve what a failed test used, and delete nothing (`test-data-retention`).
6. **Results path:** §6.
7. **Honest reporting.** Never:
   - invent results or evidence;
   - claim an action succeeded without checking it;
   - report something untested as tested;
   - report an assumption as a confirmed bug (`quality-gates §1`);
   - claim 100% coverage without the denominators.
8. **Resources:** browsers, workers and parallel starts follow qa-cpu-resource-guard; the coordinator holds the run-level limit.
9. **Evidence is part of finding.** Every agent that discovers issues runs `evidence-rules §1` steps 1–6 and 10 for each confirmed issue, automatically, with qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence and qa-issue-management (read-only) preloaded. Its screenshots follow the preservation policy (`evidence-rules §5`). A finding without its evidence and evidence status is not finished. Agents that do not execute against the application hand suspected issues to an executing agent.
10. **One issue, one ID** across all agents and files. Use the ID blocks in `run-context.md` for new issues and the existing ID for known ones.
11. **No duplicate test cases or scripts.** Existing test cases are checked before new ones are written (qa-test-analyst) or automated (sdet-automation-engineer, only in Automation Code Generation Mode: `testing-modes §3`).
12. **Retests keep old and new apart.** A retest verdict concerns the original issue only. A different defect found during a retest is a new finding with its own ID, linked to the original.
13. **No duplicate testing.** Two agents run the same check only with a stated validation reason: qa-checker's re-execution, or a retest.
14. **Conflicting findings** (two agents disagree on a result, cause or severity):
    - neither finding is changed silently;
    - the coordinator sends both to qa-lead, who decides after a re-execution by qa-checker when the evidence conflicts;
    - qa-lead escalates to qa-manager only when the decision changes scope, a deadline or the release risk, or when qa-lead is a party;
    - the decision is recorded in both reports.
15. **Completion and blockers are always reported** (`quality-gates §3`). Nothing assigned is skipped silently.
16. **Approval checkpoints.** Before any of the following, an agent stops that item, marks it *Awaiting approval (qa-lead)* in its output with the reason, and continues with its other items:
    - going outside its brief or its *Does not do* boundary;
    - cutting or skipping an assigned item, or reducing its depth;
    - changing another agent's severity, verdict or result;
    - repeating a data-changing step, or using data reserved for another agent;
    - the cases in its own *Ask qa-lead before* line (§10 of the agent file).

    The coordinator routes the request to qa-lead and dispatches the decision. User authorisations are never granted by qa-lead or qa-manager. They are asked of the user and recorded in `run-context.md` (`universal-qa-rules §7`).

## 6. Results path
1. The executing agent, with the evidence of each confirmed issue (`evidence-rules §1` steps 1–6).
2. qa-failure-triage-agent, when the cause is unclear.
3. qa-evidence-validation-agent, pass 1: files, relevance, annotations, names, Drive checks.
4. bug-reporting-agent: records and Reference links (steps 7–8).
5. qa-evidence-validation-agent, pass 2: records and Reference cells (step 9).
6. qa-checker.
7. qa-coverage-audit-agent.
8. qa-reporting-agent.
9. qa-lead review.
10. qa-manager assessment.
11. The coordinator: the testing memory (`testing-modes §6`), in every run that executed tests.

Small runs skip the steps they do not need; the coordinator decides which.

## 7. Standard agent output
Every agent's report file and final message use these 12 parts, in this order. Write `None` or `N/A – <reason>` instead of dropping a part. Agents that do not execute tests put their deliverable, or its path, in part 6.

**Report file names:**
- The default is `artifacts/reports/<agent>-<taskID>-<YYYYMMDD>.md`, unless the agent names another.
- Every report file an agent writes carries its task ID, including the files of the skills it runs (`<name>-<taskID>-<YYYYMMDD>.md`), so parallel tasks never overwrite each other. A skill run outside an agent task keeps its date-only name.
- In a team run the resource log has one writer, the coordinator. Agents that run their own browsers or workers note their throttles in their own reports.
```
## 1. Agent              name · level · task ID · requested by · date
## 2. Task               the assignment as received: mode, goal, scope, inputs
## 3. Project Context    application · environment & build · roles/accounts used (names only) · tools available
## 4. Testing Scope      in scope · out of scope (with reasons)
## 5. Actions Performed  what was actually done, in order
## 6. Execution Results  Executed / Passed / Failed / Blocked / Not Executed + the agent's own tables (or its deliverable)
## 7. Issues Found       Confirmed bugs (new, each with the standard issue output of qa-issue-management §3) · Existing issues (finding → ID) · Reopened · Observations · Questions · Non-app failures (category)
## 8. Evidence References per issue: files under SQA-Evidence/ · Reference links (Drive URL, else local file link) · evidence status · logs · network excerpts (values as recorded, nothing masked; credentials named by variable) · test data (registry names, status)
## 9. Blockers           blocker · impact · who can unblock it
## 10. Skills Used       skill → what it was used for, including the evidence and issue-reporting skills
## 11. Coverage Gaps     in-scope items not covered, and why
## 12. Completion Status Complete / Partial / Blocked (quality-gates §3) · Hand-offs (→ agent: what) · next action
```

## 8. Terms used by every agent
| Term | Values |
|---|---|
| Test status | Pass / Fail / Blocked / Not Executed |
| Finding class | Confirmed bug / Observation (including unverified findings, with what they still need) / Question / Non-app failure |
| Severity | Critical / High / Medium / Low, unless the project defines its own |
| Priority | P1 / P2 / P3 / P4, unless the project defines its own |
| Reproducibility | Always / Intermittent (n of m) / Once |
| Retest verdict | Fixed / Still Reproducible / Partially Fixed / Cannot Verify |
| Completion | Complete / Partial / Blocked |
| Evidence status | COMPLETED / BLOCKED at <step>: <reason> |
| Test data status | the seven statuses of `test-data-retention §4` |
| Readiness | Ready / Ready with risks / Not ready |
