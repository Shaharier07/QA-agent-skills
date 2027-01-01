# SQA quality gates

No agent, skill or session may call a bug **confirmed**, a check **passed**, a task **complete** or a release **ready** without the evidence below.

A claim that fails its gate is reported with the weaker status the gate names. It is never rounded up. These gates apply to every QA skill and agent in this project. Other files cite them as `sqa-quality-gates §<n>`.

## 1. Confirmed bug
A finding is a **Confirmed bug** only when all of these hold:
1. **Reproduced** in this run, on the recorded build and environment, with the steps recorded. Intermittent findings record the attempt count, and a finding seen only once stays an Observation.
2. **Expected result** from a stated source: a requirement, a business rule, the specification, or consistent behaviour elsewhere in the application. With no source, the finding is a **Question**.
3. **Cause classified as the application.** When the cause is unclear, sqa-root-cause decides it. Environment, data, automation, network, configuration and third-party causes are **Non-app failures**.
4. **Duplicate check done.** A known issue is reported as `finding → existing ID` (`sqa-core-rules §5`).
5. **Evidence on disk** for the actual result, with its evidence status (`sqa-evidence-integrity §1`, §4). Every screenshot passes the quality check of `sqa-evidence-integrity §5`; a blurred, masked, covered or cropped one is no evidence. The test data behind it is preserved and linked (`sqa-test-data-preservation §5`).

A finding that fails any of these is an **Observation** that names what it still needs (e.g. "Observation – unverified: needs a second reproduction"), a **Question**, or a **Non-app failure**. It is never a confirmed bug.

**Security findings** use the classes of `sqa-security-scope §3`. A Confirmed Vulnerability needs the five points above and those of `sqa-security-scope §4`: an observed effect, a control case, a fresh session, and independent validation for Critical and High.

## 2. Test result
- **Pass:** the check was executed in this run, and the observed actual result is recorded next to the expected result (a ledger row, report row or test-case row).
- **Fail:** the same, plus a confirmed bug (§1) or an existing issue ID. A failure with an unclear cause stays Fail and is handed to triage, and no bug is claimed yet.
- **Blocked:** names the blocker. **Not Executed:** names the reason.
- Results are never copied from earlier runs, inferred from similar checks, or given for steps that did not run.

## 3. Task completion
An agent or skill reports **Complete** only when:
1. every assigned item has a status that meets §2;
2. every confirmed bug meets §1, with evidence status `COMPLETED` or `BLOCKED at <step>: <reason>`;
3. the report has all parts of the standard output (`sqa-agent-coordination §7`), and every coverage figure has its denominator;
4. every entity it created is registered, the data of every failure is preserved, and nothing was deleted without an approval (`sqa-test-data-preservation`).

Otherwise the status is **Partial** (some items are still open) or **Blocked** (the work cannot continue), with the open items listed. "Testing is complete" is said to the user only under the same conditions.

## 4. Enforcement (who checks)
| Check | By |
|---|---|
| Own claims against §1–§3 before reporting | Every agent and skill |
| **Output gate:** an output that breaks §1–§3 is returned to its agent and stays Running, not Done | sqa-coordinator |
| No automation code in a Testing Mode output (`sqa-testing-modes §2`); the run saved to the testing memory, or the report says why not (`sqa-testing-modes §6`) | sqa-coordinator |
| Test data registered, preserved and not deleted; no credential written out (`sqa-test-data-preservation`) | sqa-coordinator (`verify`, `leaks`), sqa-evidence-checker (per finding) |
| Evidence files, links and records; the screenshot preservation check on every image (`sqa-evidence-integrity §5`) | sqa-evidence-checker (passes 1 and 2) |
| Independent re-execution of a sample of Passes and every Fail and Critical/High finding | sqa-checker |
| Security checks only inside the recorded scope, with the gate's log as proof; class, vector and reasoning of each finding | sqa-coordinator (scope), sqa-security-lead (class and score) |
| Sending back unsupported findings; deciding conflicting findings between agents (`sqa-agent-coordination §5` rule 14) | sqa-lead (escalations: sqa-manager) |
| The final report | `sqa-hero` §12 verification |

## 5. Release readiness
- **Which gates:** use the project's quality gates (sqa-architect) when they exist. Otherwise use the defaults below, and say they are defaults.
- **Evidence first:** a recommendation needs:
  - the executed results (§2);
  - the open-issue list;
  - the coverage audit with denominators (sqa-test-coverage);
  - the Testing Strategy Report's exclusions.

  Missing evidence is never read as good news. It makes the result *Not ready*, or *Ready with risks* naming the gap. It never makes the result *Ready*.

The default gates:
- **Not ready:** any open Critical bug or Confirmed Vulnerability, or a core flow (login, the main business transaction, money, permissions) failed, blocked or not tested.
- **Ready with risks:** no open Critical bug and every core flow passed, but open High bugs, Potential Vulnerabilities rated High, coverage gaps or untested areas remain. Security that was not tested is named as such. Name each risk and its impact.
- **Ready:** none of the above. Every in-scope area was executed, and no Critical or High bug is open.

## 6. Phase entry and exit criteria
The phases are the agent folders (`sqa-agent-coordination §3`).
- **Only the phases a task needs:** a narrow task enters at the phase it needs, e.g. a retest starts at phase 08 with readiness checked.
- **When an entry criterion is not met:** the phase does not start. The coordinator reports the blocker.
- **When an exit criterion is not met:** the phase ends *Partial* or *Blocked* with the open items (§3).

| Phase | Entry | Exit |
|---|---|---|
| 01 Strategy | Request understood; missing essentials asked for once | Testing Strategy Report (or its short form). Full cycle: approved by sqa-manager. |
| 02 Planning & design | The Testing Strategy Report | Test Execution Plan; test cases without duplicates; data registered and reserved per agent |
| 03 Readiness | The plan and the data | *Ready*, or *Partially Ready* with the limits named; the authorisations recorded in `run-context.md`; the test-data registry usable |
| 04–05 Execution | Phase 03 exit | Every assigned item has a status that meets §2; every confirmed finding entered the Issue Evidence Workflow (`sqa-evidence-integrity §1`); the data of every failure preserved |
| 06 Evidence & quality | Findings with their evidence | Evidence validation pass 1 done; sqa-checker's sample re-executed (§4) |
| 07 Defect triage | Validated findings | Unclear causes triaged; every confirmed bug registered with its evidence status (§1) |
| 08 Regression & retesting | A fix build or a change | Retest verdicts for the issues in scope; the selected regression scope executed |
| 09 Release readiness | Phases 04–08 exited, or their gaps named | The assessment of §5 |
