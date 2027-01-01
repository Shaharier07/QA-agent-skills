# SQA testing modes and test execution memory

**Default = testing only.** Every QA task runs in one mode, and the default is **Testing Mode**: test the application, and never write automation code. Automation code is generated only when the user explicitly asks for it. Every run that executes tests is saved to the project's testing memory.

This file overrides any instruction in a skill or agent that would turn test cases into automation scripts on its own initiative. It applies, without exception, to every QA skill, every agent in `.claude/agents/` and a main session doing QA work. Other files cite it as `sqa-testing-modes §<n>`.

## 1. Mode selection
The coordinator classifies the request **before any task starts**. A main session working alone does the same. The mode is recorded in `artifacts/run-context.md` and written into every task brief.

| Mode | Only when the user explicitly asks to | Examples |
|---|---|---|
| **Testing Mode** (the default) | test, execute test cases, explore, validate, retest, run regression, inspect, investigate an application bug | "Test the checkout", "Execute these test cases", "Retest the issue list", "Check the API", "Verify the totals on mobile and in RTL" |
| **Automation Code Generation Mode** | generate, create, convert or implement automation code | "Generate automation code from these test cases", "Convert my Excel test cases into Playwright scripts", "Generate BDD automation for the login test cases", "Create Cucumber feature files and Playwright step definitions" |
| **Automation Review Mode** | review, debug or improve existing automation code | "Review our Cypress suite", "Why does this spec fail?", "Improve the locators in the login tests" |
| **Automation Execution Mode** | execute existing automation scripts | "Run the Playwright suite on staging", "Run the smoke specs" |

- **Ambiguous request:** Testing Mode. Ask only when the request cannot be carried out without knowing whether code is wanted.
- **No automatic switching:** a mode changes only on a new, explicit request from the user. None of these is a request for automation, alone or together:
  - test cases exist (in Excel or elsewhere);
  - Playwright or another framework is installed, or an automation project exists;
  - sqa-automation-engineer is available;
  - testing is complete;
  - the testing memory holds scenarios;
  - a strategy report, a plan or an agent's hand-off recommends automation.
- **Several modes in one request** (e.g. "test the checkout, then generate Playwright scripts for its test cases"): each part runs in its own mode, in the order the user gave. `run-context.md` records each part with its mode.
- **Recommendations stay recommendations:** in Testing Mode a report may list automation candidates under its recommendations. Nobody acts on them until the user asks.

## 2. Testing Mode (the default)
**Allowed:**
- executing tests with the session's browser or device tool, including its page-evaluate calls (a browser MCP may run Playwright underneath). This is the only way the UI is driven in Testing Mode: the project's own framework is never driven through written code, saved or not;
- API requests through the project's API client, an existing collection run as requests, or one-off commands such as curl; read-only database queries; all as the other rules allow;
- the skills' own helpers: Excel, annotation, evidence naming, Drive, the test-data registry, CPU readings.

**Not allowed,** by any agent or skill:
1. generating Playwright, Cypress, Selenium or any other automation code;
2. creating automation scripts, specs, page objects, fixtures or API test collections;
3. creating feature files or step definitions;
4. creating an automation framework or its configuration;
5. modifying existing automation scripts;
6. dispatching sqa-automation-engineer or sqa-automation-reviewer;
7. converting executed test cases into automation scripts.

This holds wherever the code would go, and whether or not it is saved: the project, `artifacts/`, a temporary file, or an inline command (e.g. `node -e`).

**No browser or device tool:**
- A check that cannot run without written automation code is **Blocked** with that reason (`sqa-hero` §3).
- sqa-environment-checker reports the UI checks as Blocked even when the project has a framework installed.
- The report says the user may provide the tool, or ask for an automation mode.

**Output gate** (`sqa-quality-gates §4`): a Testing Mode output that contains automation code, or created automation files, is returned to its agent.

## 3. Automation Code Generation Mode
Only after an explicit request (§1). Code generation does not use the Testing Strategy Report, the minimum test depth or test accounts: it follows the steps below.
- **Agents:**
  - sqa-automation-engineer writes the code;
  - sqa-architect joins only when an architecture decision is needed: no framework exists, or the requested framework or structure is new to the project;
  - sqa-automation-reviewer always reviews the result.
- **Steps:**
  1. Analyse the existing automation: framework, configuration, folders, fixtures, utilities, page objects and conventions.
  2. Read the test cases the user supplied or named. Only those are automated. Checks executed earlier in the same request count as named, with their IDs recorded in `run-context.md`.
  3. **Choose the framework:**
     - the one the user requested;
     - otherwise the project's existing one;
     - ask only when an essential decision cannot be determined from the project (e.g. no framework exists and none was named). A framework new to the project that the user did not name needs sqa-architect's decision and the user's approval.
  4. Generate the code in the requested style (e.g. plain specs, or BDD feature files with step definitions), in the project's own test folder.
  5. Reuse the existing fixtures, utilities, page objects and configuration. Never build a parallel setup. A teardown closes sessions only; what a test creates is registered and kept (`sqa-test-data-preservation §2`).
  6. Avoid duplicates: search the suite for each TC ID and flow before writing.
  7. Validate the generated code with the project's own checks: type check, lint, the runner's test listing. Run the tests only when the request includes running them, or `run-context.md` records the user's authorisation.
  8. sqa-automation-reviewer reviews the code, and sqa-automation-engineer fixes its findings.
  9. **Summarise:**
     - the files created or changed;
     - each TC ID → its spec and test title;
     - the test cases not automated, with reasons;
     - the validation results.

## 4. Automation Review Mode
- sqa-automation-reviewer reviews the code the user named and reports. It never edits.
- **Diagnosis** ("why does it fail?", debug): read-only analysis plus reproduction runs. It ends with the recommended fix.
- **Changes** are made only when the request asks to fix or improve the scripts, by sqa-automation-engineer:
  - only in the scripts the request covers, and only as far as it covers them;
  - the changed lines are then re-reviewed.
- **Quarantining, disabling or deleting a test** also needs the user's request. sqa-lead's agreement is an extra check, never a substitute (`sqa-agent-coordination §5` rule 16).
- No new test cases are automated.

## 5. Automation Execution Mode
- sqa-automation-engineer runs the existing scripts or suite the user named, within sqa-cpu-guard, and analyses the failures. sqa-failure-analyst takes the unclear or bulk failures.
- **Cleanup check first:** a suite whose teardown, fixtures or pipeline delete test data is not run until the user decides (`sqa-test-data-preservation §1`). It is reported with its recommended fix.
- **No new scripts:** a broken or flaky script is reported with its recommended fix. It is changed only when the request includes fixing it, and then §4 applies.
- Application bugs found this way go through the Issue Evidence Workflow (`sqa-evidence-integrity §1`).
- A code review is not part of this mode. When one is needed, the report recommends it (Automation Review Mode).

## 6. Test execution memory
Every run that executes tests, in any mode, is saved to a persistent, project-specific testing memory. It tells later runs what was tested, what failed and what is still open.

**Where it is kept:**
1. **The project's existing testing memory or history, when it belongs to the same project:** reuse it and follow its conventions. Examples: a location named in the project's CLAUDE.md or QA guide, an existing `project-memory/` folder, an earlier `artifacts/regression/history.md`.
2. **Otherwise** `project-memory/<project-id>/`, at the root of the project the session works in, with these files:

| File | Holds |
|---|---|
| `project-context.md` | Project name and ID, application, environments and URLs, modules and features, roles (names only), tools, known limitations, the links to the latest Project Context Report, and the permanent screenshot rule (rule 9 below) |
| `test-execution-history.md` | One record per TC ID: project ID, module, feature, description, expected result, latest status and actual result, issue (new or existing ID), reproduction steps for failures, test data (registry names), evidence references, environment (build, browser or device, role name), execution date, and the history of earlier executions and retests |
| `known-issues.md` | One record per issue found or referenced: ID, title, module, severity, status, first found, retest verdicts with dates, evidence references, and where the issue record lives |
| `regression-history.md` | One entry per regression or retest run: date, build, scope, executed, passed, failed, blocked, regressions, fixes verified |
| `testing-observations.md` | Observations, questions, non-app failures, environment notes and known limitations, each labelled with its class |

**Project:** one application under test, with its own issue list.
- A workspace that tests several applications gives each its own project ID.
- Each such project's evidence root is then `SQA-Evidence/<project-id>/`: the `root` of sqa-evidence-naming. The folders and file names inside are unchanged.
- The evidence root is recorded in `run-context.md`.

**Who writes:**
- **The coordinator** (or the main session working alone) is the memory writer (`sqa-agent-coordination §5` rule 4).
- **When:** at run close, after the output gate and sqa-checker, and after the sqa-lead review and the sqa-manager assessment when they run. Decisions made in review are then saved, and nothing is saved twice.
- **Sources:** the final report (sqa-report-writer's consolidated figures, when it ran) and the review decisions.
- **Without a coordinator** (an agent started directly without a brief, or a skill run alone): the session that ran the tests writes it at the end, or reports `Testing memory: NOT SAVED – <reason>`.

**Rules:**
1. **One folder per project:**
   - the project ID is recorded in `run-context.md`;
   - one project's results never go into another project's memory;
   - the project is never guessed. An unidentified project is asked about, or the results are not saved and the report says why.
2. **No duplicate records:** update a record's latest status in place and append to its history. Never add a second record for the same TC ID or issue ID.
3. **History is kept:** earlier executions are never deleted or rewritten.
4. **Only verified results are stored:**
   - what was executed in this run, with its status (`sqa-quality-gates §2`) and finding class (`sqa-quality-gates §1`);
   - observations are stored as observations, never as bugs;
   - nothing planned, assumed or copied is stored as a result.
5. **No secrets:** never store passwords, tokens, keys, cookies or personal data in the memory files. Leave them out. Credentials are in the test-data registry only (`sqa-test-data-preservation §6`).
6. **Evidence by reference:** evidence is stored as links (Drive URLs or local file links, `sqa-evidence-integrity §2`), never as copies.
7. **Memory is never a result:** it informs the next run (scope, priorities, retests, regression history). Every status is still executed in its own run (`sqa-quality-gates §2`).
8. **When it cannot be saved** (no write access, an unidentified project, a read-only environment):
   - the final report says plainly `Testing memory: NOT SAVED – <reason>`;
   - it lists what would have been saved.
9. **The permanent screenshot rule is part of every project's memory.** `project-context.md` (or the project's own equivalent) carries it word for word. Add it when it is missing, and never remove it: "All evidence screenshots must preserve 100% of the original visible application information. Blurring, masking, hiding, redacting, pixelating, or covering any screenshot information is strictly prohibited. Annotations must only highlight issues without obstructing original content." (`sqa-evidence-integrity §5`)
