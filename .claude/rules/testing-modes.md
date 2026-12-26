# Testing modes and test execution memory

**Default = testing only.** Every QA task runs in one mode, and the default is **Testing Mode**: test the application, and never write automation code. Automation code is generated only when the user explicitly asks for it. Every run that executes tests is saved to the project's testing memory.

This file overrides any instruction in a skill or agent that would turn test cases into automation scripts on its own initiative. It applies, without exception, to every QA skill, every agent in `.claude/agents/` and a main session doing QA work. Other files cite it as `testing-modes §<n>`.

## 1. Mode selection
The coordinator classifies the request **before any task starts**. A main session working alone does the same. The mode is recorded in `artifacts/run-context.md` and written into every task brief.

| Mode | Only when the user explicitly asks to | Examples |
|---|---|---|
| **Testing Mode** (the default) | test, execute test cases, explore, validate, retest, run regression, inspect, investigate | "Test the checkout", "Execute these test cases", "Retest the issue list", "Check the API", "Verify the totals on mobile and in RTL" |
| **Automation Code Generation Mode** | generate, create, convert or implement automation code | "Generate automation code from these test cases", "Convert my Excel test cases into Playwright scripts", "Generate BDD automation for the login test cases", "Create Cucumber feature files and Playwright step definitions" |
| **Automation Review Mode** | review, debug or improve existing automation code | "Review our Cypress suite", "Why does this spec fail?", "Improve the locators in the login tests" |
| **Automation Execution Mode** | execute existing automation scripts | "Run the Playwright suite on staging", "Run the smoke specs" |

- **Ambiguous request:** Testing Mode. Ask only when the request cannot be carried out without knowing whether code is wanted.
- **No automatic switching:** a mode changes only on a new, explicit request from the user. None of these is a request for automation, alone or together:
  - test cases exist (in Excel or elsewhere);
  - Playwright or another framework is installed, or an automation project exists;
  - sdet-automation-engineer is available;
  - testing is complete;
  - the testing memory holds scenarios;
  - a strategy report, a plan or an agent's hand-off recommends automation.
- **Several modes in one request** (e.g. "test the checkout, then generate Playwright scripts for its test cases"): each part runs in its own mode, in the order the user gave. `run-context.md` records each part with its mode.
- **Recommendations stay recommendations:** in Testing Mode a report may list automation candidates under its recommendations. Nobody acts on them until the user asks.

## 2. Testing Mode (the default)
**Allowed:**
- executing tests with the session's browser tool, including its page-evaluate calls (a browser MCP may run Playwright underneath);
- API clients, read-only database queries, and device or emulator tools, as the other rules allow;
- the skills' own helpers: Excel, annotation, evidence naming, Drive, CPU readings.

**Not allowed,** by any agent or skill:
1. generating Playwright, Cypress, Selenium or any other automation code;
2. creating automation scripts, specs, page objects or fixtures;
3. creating feature files or step definitions;
4. creating an automation framework or its configuration;
5. modifying existing automation scripts;
6. dispatching sdet-automation-engineer or automation-code-review-agent;
7. converting executed test cases into automation scripts.

This holds wherever the code would go: the project, `artifacts/`, or a temporary file. A check that cannot run without written automation code (e.g. the session has no browser tool) is **Blocked** with that reason (`qa-hero-orchestrator` §3). The report then says the user may provide the tool or ask for Automation Code Generation Mode.

**Output gate** (`quality-gates §4`): a Testing Mode output that contains automation code, or created automation files, is returned to its agent.

## 3. Automation Code Generation Mode
Only after an explicit request (§1).
- **Agents:**
  - sdet-automation-engineer writes the code;
  - test-architect joins only when an architecture decision is needed: no framework exists, or the requested framework or structure is new to the project;
  - automation-code-review-agent always reviews the result.
- **Steps:**
  1. Analyse the existing automation: framework, configuration, folders, fixtures, utilities, page objects and conventions.
  2. Read the test cases the user supplied or named. Only those are automated.
  3. **Choose the framework:**
     - the one the user requested;
     - otherwise the project's existing one;
     - ask only when an essential decision cannot be determined from the project (e.g. no framework exists and none was named). A new framework needs test-architect's decision and the user's approval.
  4. Generate the code in the requested style (e.g. plain specs, or BDD feature files with step definitions), in the project's own test folder.
  5. Reuse the existing fixtures, utilities, page objects and configuration. Never build a parallel setup.
  6. Avoid duplicates: search the suite for each TC ID and flow before writing.
  7. Validate the generated code with the project's own checks: type check, lint, the runner's test listing. Run the tests only when the request includes running them, or `run-context.md` records the user's authorisation.
  8. automation-code-review-agent reviews the code, and sdet-automation-engineer fixes its findings.
  9. **Summarise:**
     - the files created or changed;
     - each TC ID → its spec and test title;
     - the test cases not automated, with reasons;
     - the validation results.

## 4. Automation Review Mode
- automation-code-review-agent reviews the code the user named and reports. It never edits.
- **Changes** (debug, fix, improve) are made by sdet-automation-engineer:
  - only in the scripts the request covers, and only as far as it covers them;
  - the changed lines are then re-reviewed.
- Running a script to reproduce its problem is part of debugging. No new test cases are automated.

## 5. Automation Execution Mode
- sdet-automation-engineer runs the existing scripts or suite the user named, within qa-cpu-resource-guard, and analyses the failures. qa-failure-triage-agent takes the unclear or bulk failures.
- **No new scripts:** a broken or flaky script is reported with its recommended fix. It is changed only when the request includes fixing it, and then §4 applies.
- Application bugs found this way go through the Issue Evidence Workflow (`evidence-rules §1`).

## 6. Test execution memory
Every run that executes tests, in any mode, is saved to a persistent, project-specific testing memory. It tells later runs what was tested, what failed and what is still open.

**Where it is kept:**
1. **The project's existing testing memory or history, when it has one:** reuse it and follow its conventions. Examples: a location named in the project's CLAUDE.md or QA guide, an existing `project-memory/` folder, an earlier `artifacts/regression/history.md`.
2. **Otherwise** `project-memory/<project-id>/`, at the root of the project the session works in, with these files:

| File | Holds |
|---|---|
| `project-context.md` | Project name and ID, application, environments and URLs, modules and features, roles (names only), tools, known limitations, and the links to the latest Project Context Report |
| `test-execution-history.md` | One record per TC ID: project ID, module, feature, description, expected result, latest status and actual result, issue (new or existing ID), reproduction steps for failures, evidence references, environment (build, browser or device, role name), execution date, and the history of earlier executions and retests |
| `known-issues.md` | One record per issue found or referenced: ID, title, module, severity, status, first found, retest verdicts with dates, evidence references, and where the issue record lives |
| `regression-history.md` | One entry per regression or retest run: date, build, scope, executed, passed, failed, blocked, regressions, fixes verified |
| `testing-observations.md` | Observations, questions, non-app failures, environment notes and known limitations, each labelled with its class |

**Who writes:**
- one writer per run, named in `run-context.md` (`agent-communication-rules §5` rule 4): qa-reporting-agent when the run has one, otherwise the coordinator, or the main session working alone;
- it writes at run close, after the output gate and qa-checker, from the collected outputs.

**Rules:**
1. **One folder per project:**
   - the project ID is recorded in `run-context.md`;
   - one project's results never go into another project's memory;
   - the project is never guessed. An unidentified project is asked about, or the results are not saved and the report says why.
2. **No duplicate records:** update a record's latest status in place and append to its history. Never add a second record for the same TC ID or issue ID.
3. **History is kept:** earlier executions are never deleted or rewritten.
4. **Only verified results are stored:**
   - what was executed in this run, with its status (`quality-gates §2`) and finding class (`quality-gates §1`);
   - observations are stored as observations, never as bugs;
   - nothing planned, assumed or copied is stored as a result.
5. **No secrets:** never store passwords, tokens, keys, cookies or personal data. Mask them as in `evidence-rules §4`.
6. **Evidence by reference:** evidence is stored as links (Drive URLs or local file links, `evidence-rules §2`), never as copies.
7. **Memory is never a result:** it informs the next run (scope, priorities, retests, regression history). Every status is still executed in its own run (`quality-gates §2`).
8. **When it cannot be saved** (no write access, an unidentified project, a read-only environment):
   - the final report says plainly `Testing memory: NOT SAVED – <reason>`;
   - it lists what would have been saved.
