---
name: qa-cpu-resource-guard
description: Use whenever a QA run will start more than one agent, browser instance or Playwright worker, or any heavy test run (full application crawl, viewport/theme/language/browser matrices, performance measurement) - keeps total CPU below the 95% hard ceiling (aim below 85%) by checking CPU before each start, starting agents and workers one at a time, holding the queue and reducing parallelism when CPU rises, and logging every decision. The single owner of all CPU rules for the qa-* skills.
---

# Skill: CPU Resource Guard (Agents, Browsers, Workers)

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Skill Name
`qa-cpu-resource-guard` — CPU Resource Guard: the one place for CPU rules (other skills point here)

## 2. Description
When several QA agents run in parallel (each often with its own browser), the machine can reach 100% CPU. Then browsers freeze, pages time out, screenshots capture half-rendered states, and false Fails appear. This skill controls **how many agents run at once** so that total CPU usage stays **below 95%**.

## 3. Objective
- Total system CPU never stays at or above **95%** during a multi-agent run.
- Test results are never damaged by machine overload: no false Fail from timeouts caused by our own load, and no Pass for a test that did not finish.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- If an agent's tests were cut short because of CPU limits, those tests are **Not Executed** (reason: `paused – CPU limit`), never Pass or Fail.
- A failure that only appears while CPU is ≥ 95% (timeout, slow render, missing element) must be re-run at normal load before it is reported as a bug.
- Stop or pause only the agents/processes **this run started**. Never kill the user's other programs.

**What "CPU %" means here**
- **Total system CPU** across all cores, 0–100% (= 100 − idle%).
- Not per-process CPU: in `top`, one process can show 200–800% on a multi-core machine. Do not compare that number with 95%.

**How to read CPU** (take 2–3 samples over ~5 s and use the average, so a short spike does not count):
- macOS: `top -l 3 -s 2 -n 0 | grep "CPU usage"` → CPU % = 100 − idle% (use the last lines, not the first).
- Linux: `vmstat 2 3` → CPU % = 100 − `id` column (last rows).
- Windows: `typeperf "\Processor(_Total)\% Processor Time" -sc 3`.
- Number of cores: `sysctl -n hw.ncpu` (macOS) / `nproc` (Linux).
- To see what is using the CPU: `ps -Ao pid,pcpu,comm -r | head -15` (macOS) / `ps -eo pid,pcpu,comm --sort=-pcpu | head -15` (Linux).

**Thresholds**

| Level | Total CPU | Action |
|---|---|---|
| Normal | < 70% | May start the next queued agent |
| Caution | 70–84% | May start the next agent only if it is light (no browser), otherwise wait |
| High | 85–94% | Start nothing new; keep running agents going |
| **Limit** | **≥ 95%** | Hold the queue; reduce parallelism (see below) |

95% is a hard ceiling, never a target: aim to keep total CPU below 80–85%. The project may set lower limits (for example on a shared machine). The 95% limit can be lowered but never raised.

**Single-session runs** (one agent driving several browsers, pages or Playwright workers): apply the same table to browser instances and workers instead of agents. Start them one at a time; at High drop to one browser and `workers: 1`; at Limit pause new actions until CPU stays below 85% for 2 checks, then resume sequentially. Go slower rather than skip checks or lower evidence quality.

**Parallel agent limit**
- Starting limit: **2** parallel agents. Hard maximum: `min(4, cores ÷ 2)`, rounded down, and at least 1.
- Agents that open a browser or run test workers are **heavy**: the execution and specialist agents (e.g. qa-engineer, sdet-automation-engineer, qa-exploratory-testing-agent, the responsive, RTL, integration, security, accessibility, visual, cross-browser and edge-case agents), and qa-environment-readiness-agent, qa-failure-triage-agent, qa-retest-validation-agent and qa-checker while they reproduce. qa-performance-agent is heavy and runs **alone**. Reading/writing agents (planning, analysis, coverage, reporting, management) are **light**.
- Never run two heavy agents that each open several viewports, languages or roles at the same moment if CPU is already in Caution.

**Before dispatching each agent**
1. Read CPU (average of the samples).
2. Start the agent only if the level allows it (see the table) and the running count is below the parallel limit.
3. Wait ~30–60 s after the start (browser launch is the peak), read CPU again, then decide on the next agent.
4. Start agents **one at a time**, never a batch at once.

**During the run** (check every ~30–60 s while agents are running; use a background monitor if one is available instead of busy-waiting)
- CPU ≥ 95% in **2 consecutive** checks →
  1. Hold the queue (start nothing new).
  2. Lower the parallel limit by 1 for the rest of the run.
  3. Let running agents finish; do not kill them, so no half-done work is lost.
- CPU still ≥ 95% for **~3 minutes** → stop the **lowest-priority** agent that this run started (keep Critical/money/permission work running). Its unfinished tests → Not Executed (`paused – CPU limit`); put it back in the queue to rerun later from those tests.
- CPU ≥ 95% caused by programs **not** started by this run → do not touch them. Hold the queue, record which process it is, and tell the user.
- CPU back below 85% for 2 checks → resume the queue, still one agent at a time. Raise the limit again only after 5 minutes below 70%.

**Ways to reduce CPU per agent** (tell each dispatched agent to use them):
- Run browsers **headless**; one browser per agent; close tabs, pages and contexts after use.
- Playwright: `workers: 1` per agent unless CPU is in Normal; no `fullyParallel` while multiple agents run.
- Capture screenshots only on failures and evidence steps, not on every step.
- Do not run builds, dev-server rebuilds, watchers or video recording at the same time as browser tests.
- Split long viewport × theme × language matrices into batches run one after another.

**Memory and browser reuse**
- Check memory alongside CPU: macOS `memory_pressure -Q` (or `vm_stat`), Linux `free -m`, Windows `typeperf "\Memory\Available MBytes" -sc 1`. Treat memory pressure "warn", heavy swapping, or less than ~15% free memory like the **High** level: start nothing new.
- Avoid unnecessary browser instances. Each agent uses one browser process, with separate contexts per role, rather than a new browser per test.
- Reuse a logged-in context for the same role only when no state can leak between tests. Close pages and contexts as soon as they are done.
- Avoid memory-heavy duplicate work: never run two crawlers on the same app, never capture the same full-page screenshot twice, and split large viewport × theme × language matrices into batches.
- If CPU or memory cannot be read, use the conservative limit: **one agent and one browser at a time**, and record the reason.

**Log** — `artifacts/reports/resource-log-<YYYYMMDD>.md`:
```
| Time | CPU % | Level | Running agents | Queued | Action / reason |
```
Example row: `| 14:32:10 | 96 | Limit | qa-engineer, responsive-theme-agent | rtl-localization-agent | Held queue, limit 2 → 1 |`

## 5. Execution Steps
1. Read the number of cores and set the parallel limit (start 2, maximum `min(4, cores ÷ 2)`).
2. Read the baseline CPU before starting anything; if it is already ≥ 85%, report it and start agents one at a time only when it drops.
3. Order the queue by priority (Critical/money/permission first) and mark each agent heavy or light.
4. Dispatch agents one by one using the *Before dispatching each agent* rules.
5. Monitor CPU during the run and apply the *During the run* rules.
6. Write every start, hold, limit change, pause and resume in the resource log.
7. At the end, re-run any Fail that happened only while CPU was ≥ 95% before it is reported as a bug.
8. Report peak CPU, time spent at ≥ 95%, agents paused/re-queued, and tests marked Not Executed because of CPU.

## 6. Testing Checklist
- [ ] Cores read and parallel limit set
- [ ] Baseline CPU recorded before the first agent
- [ ] CPU checked before every dispatch; agents started one at a time
- [ ] CPU monitored during the run (every ~30–60 s)
- [ ] No period of ≥ 95% longer than ~3 minutes without action
- [ ] Only processes started by this run were paused/stopped
- [ ] Tests interrupted by CPU limits marked Not Executed with a reason
- [ ] Fails seen only under high load re-run at normal load
- [ ] Resource log written

## 7. Expected Results
The multi-agent run completes with total CPU below 95% except for short spikes (< 2 consecutive checks). Every hold, limit change and pause is logged, and no test status was affected by overload.

## 8. Pass/Fail Criteria
- **Pass**: CPU never stayed ≥ 95% for 2+ consecutive checks without the required action, all checklist items are true, and the log is complete.
- **Fail**: any of these:
  - agents started in a batch, or without a CPU check;
  - CPU stayed ≥ 95% without holding the queue / lowering the limit;
  - a process not started by this run was stopped;
  - tests cut short reported as Pass or Fail instead of Not Executed;
  - a load-only Fail reported as a bug without a re-run;
  - no resource log.
- **Blocked**: CPU cannot be read on this machine (no permission / unsupported OS). Then run agents **one at a time** (parallel limit 1) and record the reason.

## 9. Required Inputs and Outputs
**Inputs**: list of agents to dispatch with their priority; OS; optional project CPU limit (≤ 95%); optional parallel limit.

**Outputs**:
- `artifacts/reports/resource-log-<YYYYMMDD>.md`
- Summary for the caller: `{ cores, parallelLimitStart, parallelLimitEnd, baselineCpu, peakCpu, secondsAt95Plus, agentsPaused: [...], testsNotExecutedForCpu: N }`
