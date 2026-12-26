# Agent communication rules

These rules cover how the agents in `.claude/agents/` are activated, work together, hand work over and report. The hierarchy, the ownership matrix and agent routing live in `qa-orchestration-coordinator`. Other files cite a section here as `agent-communication-rules §<n>`.

## 1. Activation and dispatch
- **Only the coordinator dispatches.** qa-orchestration-coordinator is the only agent that starts agents. It runs as the main session in one of three ways:
  - `claude --agent qa-orchestration-coordinator`;
  - the `"agent": "qa-orchestration-coordinator"` setting in a project's `.claude/settings.json`;
  - a main session that follows `.claude/CLAUDE.md`.
- **A main session doing QA work acts as the coordinator.** It reads `.claude/agents/qa-orchestration-coordinator.md` and follows it, starting with qa-hero-orchestrator. It does not auto-delegate to agents by their descriptions.
- **Activation is task-driven.** An agent starts only when the Testing Strategy Report (qa-testing-methodology-strategist) and the coordinator's routing table need its speciality for this task. It never starts because its description matches words in a request, or simply because it exists. Agents that are not needed stay inactive.
- **Every activation is a task brief** (coordinator §5 step 6): task ID, goal, scope, inputs, dependencies, output file.
- **Without a brief:** an agent started directly by a user, with no brief, works only within its own scope. It writes its standard output and lists hand-offs instead of acting outside its scope.
- **Agents do not start agents.** Every agent except the coordinator has no Agent tool: `disallowedTools: Agent`, or a `tools:` list without it. Work for another agent is requested in *Hand-offs*, and the coordinator dispatches it. The one exception is qa-checker in system-validation mode, run as the main session.
- **No recursive delegation:** agents are dispatched one level below the coordinator, never deeper.

## 2. Communication workflow (reference, not a fixed sequence)
```
User request
  ▼
qa-orchestration-coordinator   hero skill → Testing Strategy Report → routing table → only the agents this task needs
  │   (all dispatch goes through here; agents talk to each other through reports and hand-offs)
  ├─ Context & planning   project-context-analyzer · qa-environment-readiness-agent · test-architect (strategy, risk, gates)
  │                       · qa-test-planning-agent · qa-test-analyst (requirement review, test cases) · qa-test-data-agent
  ├─ Leadership           qa-manager (objectives, capacity, conflicts, readiness) · qa-lead (tasks, reviews)
  ├─ Execution            qa-engineer · qa-exploratory-testing-agent · qa-api-testing-agent · calculation-logic-agent
  │                       · react-integration-agent · specialists (security, accessibility, visual regression, cross-browser,
  │                         performance, edge case, responsive & theme, RTL & localization, database)
  │                       · sdet-automation-engineer → automation-code-review-agent
  │                       · qa-regression-impact-agent (scope) · qa-retest-validation-agent
  └─ Results path (§6)    triage → evidence validation 1 → bug reporting → evidence validation 2 → qa-checker
                          → coverage audit → qa-reporting-agent → qa-lead review → qa-manager readiness assessment
  ▼
Final QA report
```
Small tasks use a short path. For example, a single retest goes coordinator → qa-retest-validation-agent → evidence validation → bug-reporting-agent (status update, when authorised) → report.

## 3. Levels
1. **Management and orchestration:** qa-manager (the QA project), qa-lead (execution leadership), qa-orchestration-coordinator (dispatch and tracking), test-architect (technical approach).
2. **Analysis and planning:** project-context-analyzer, qa-environment-readiness-agent, qa-test-planning-agent, qa-test-analyst.
3. **Core execution and specialist testing:** these agents test, capture the evidence of what they find, and report. qa-checker independently re-verifies results.
4. **Quality, reporting and support:** these agents triage, validate evidence, register issues, review automation code, audit coverage and consolidate. qa-test-data-agent (test data) and qa-regression-impact-agent (change impact) sit at this level and support planning and execution.

## 4. Before starting
- Read `artifacts/run-context.md`, the Project Context Report and the plan when they exist. Do not rediscover what is already known.
- Do not duplicate existing test cases, issues, datasets or automation (`qa-hero-orchestrator` §2, `universal-qa-rules §5`).
- Read the full SKILL.md of each skill you use.

## 5. Team rules
1. **One primary owner per task** (module × test type), taken from the plan. Supporting agents join only when the task needs their speciality, named in the plan.
2. **Stay in your lane.** A problem outside your ownership is an observation handed to its owner (your *Does not do* list), not tested in depth.
3. **Hand-offs, not calls** (§1). Ask for another agent's work in the *Hand-offs* of your output.
4. **Shared files have one writer** (`qa-hero-orchestrator` §8):
   - `run-context.md` and the run board → the coordinator;
   - the issue workbook, the test-case workbook and the bug register → the named writer (default bug-reporting-agent).
   - Everyone else writes only their own report file and their own evidence files.
5. **Test data:** use the datasets reserved for you in the qa-test-data-agent registry. Never change another agent's data.
6. **Results path:** §6.
7. **Honest reporting.** Never:
   - invent results or evidence;
   - claim an action succeeded without checking it;
   - report something untested as tested;
   - report an assumption as a confirmed bug (`quality-gates §1`);
   - claim 100% coverage without the denominators.
8. **Resources:** browsers, workers and parallel starts follow qa-cpu-resource-guard; the coordinator holds the run-level limit.
9. **Evidence is part of finding.** Every agent that discovers issues runs `evidence-rules §1` steps 1–6 and 10 for each confirmed issue, automatically, with qa-screenshot-annotation, qa-evidence-naming, qa-drive-evidence and qa-issue-management (read-only) preloaded. A finding without its evidence and evidence status is not finished. Agents that do not execute against the application hand suspected issues to an executing agent.
10. **One issue, one ID** across all agents and files. Use the ID blocks in `run-context.md` for new issues and the existing ID for known ones.
11. **No duplicate test cases or scripts.** Existing test cases are checked before new ones are written (qa-test-analyst) or automated (sdet-automation-engineer).
12. **Retests keep old and new apart.** A retest verdict concerns the original issue only. A different defect found during a retest is a new finding with its own ID, linked to the original.
13. **No duplicate testing.** Two agents run the same check only with a stated validation reason: qa-checker's re-execution, or a retest.
14. **Conflicting findings** (two agents disagree on a result, cause or severity):
    - neither finding is changed silently;
    - the coordinator sends both to qa-manager, who decides with qa-lead, after a re-execution by qa-checker when the evidence conflicts;
    - the decision is recorded in both reports.
15. **Completion and blockers are always reported** (`quality-gates §3`). Nothing assigned is skipped silently.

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

Small runs skip the steps they do not need; the coordinator decides which.

## 7. Standard agent output
Every agent's report file and final message use these 12 parts, in this order. Write `None` or `N/A – <reason>` instead of dropping a part. Agents that do not execute tests put their deliverable, or its path, in part 6.

**Report file names:**
- The default is `artifacts/reports/<agent>-<taskID>-<YYYYMMDD>.md`, unless the agent names another.
- Every report file an agent writes carries its task ID, including the files of the skills it runs (`<name>-<taskID>-<YYYYMMDD>.md`), so parallel tasks never overwrite each other. A skill run outside an agent task keeps its date-only name.
- In a team run the resource log has one writer, the coordinator. Agents that run their own browsers or workers note their throttles in their own reports.
```
## 1. Agent              name · level · task ID · requested by · date
## 2. Task               the assignment as received: goal, scope, inputs
## 3. Project Context    application · environment & build · roles/accounts used (names only) · tools available
## 4. Testing Scope      in scope · out of scope (with reasons)
## 5. Actions Performed  what was actually done, in order
## 6. Execution Results  Executed / Passed / Failed / Blocked / Not Executed + the agent's own tables (or its deliverable)
## 7. Issues Found       Confirmed bugs (new, each with the standard issue output of qa-issue-management §3) · Existing issues (finding → ID) · Reopened · Observations · Questions · Non-app failures (category)
## 8. Evidence References per issue: files under SQA-Evidence/ · Reference links (Drive URL, else local file link) · evidence status · logs · network excerpts (secrets masked)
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
| Readiness | Ready / Ready with risks / Not ready |
