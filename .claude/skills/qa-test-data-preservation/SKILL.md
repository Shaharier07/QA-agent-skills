---
name: qa-test-data-preservation
description: Use when testing creates, uses, changes or would clean up test data - before creating users, accounts, orders, documents or any other record; when a test fails and its data is needed to reproduce the bug; when linking test data to a defect; when someone asks to delete, reset or clean up test data; and when writing, running or reviewing automation with teardown, afterEach, fixture or pipeline cleanup. Keeps every entity registered in .env.test-data.local, and never deletes one without a person's approval. For any project, framework or platform.
---

# Skill: Test Data Preservation & Retention

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply. `test-data-retention` holds the policy this skill carries out; if it is not in your context, read it first.

## 1. Purpose and scope
Keeps the data that testing creates, so that a bug can still be reproduced next week with the same user, the same order and the same state.
- **In scope:** the registry of created entities and its statuses; protecting data after a failure; linking it to the defect; the reproduction data summary; the approval path for a deletion; finding destructive cleanup in automation.
- **Not in scope (owner):** which data a test needs, datasets and reservations → qa-test-data-agent. Whether stored data is correct → qa-data-integrity-testing. Screenshots → qa-screenshot-annotation. Issue records → qa-issue-management. Writing automation → sdet-automation-engineer.

## 2. When to activate
- Before the first record of a run is created, and for every record after it.
- When a test fails, before anything else touches its data.
- When a defect gets its ID, is fixed or is rejected.
- When anyone asks for cleanup, a reset or a deletion.
- When automation is written, changed, reviewed or run.

## 3. Required inputs
- From `run-context.md`: the environment, the write authorisation, your task ID, the registry path when it is not the default, and any deletion authorisation.
- The scenario (TC ID or charter) each entity is for.

## 4. Workflow
Run the tool from the root of the project under test. `--by <agent>` names you in the audit log.
```bash
R=".claude/skills/qa-test-data-preservation/scripts/test_data_registry.py"
```
**1. Prepare, once per run.** `init` creates the file, keeps it out of git, restricts it to its owner and proves it is writable. Exit code 2 means **stop: create no data**, and report the work as Blocked. The coordinator runs it; working alone, you do.
```bash
python3 $R init
```
**2. Look before you create.** Reuse a registered entity that fits, and reserve it.
```bash
python3 $R list --type TEST_USER --role vendor --environment staging --reusable
python3 $R reserve QA_TEST_USER_004 --for <task ID>        # free ... when the task ends
```
**3. Create → save → verify.** Register first, so a crash cannot lose the reference. Then create the entity in the application, read its real ID back, and confirm it.
```bash
python3 $R add TEST_USER EMAIL=qa_user_001@example.test USERNAME=qa_user_001 ROLE=vendor \
  ENVIRONMENT=staging BASE_URL=<url> SCENARIO=TC-LOGIN-01 EXECUTION_ID=<task ID> --generate PASSWORD
python3 $R confirm QA_TEST_USER_001 ID=user_12345 --read-back "user list shows it as Active"
```
- `--generate PASSWORD` creates and stores a password. A given credential goes in through `--secret FIELD`, on standard input. On the command line it is refused.
- In a shell, use credentials by name: `set -a; . ./.env.test-data.local; set +a`, then `"$QA_TEST_USER_001_PASSWORD"`. To type one into a browser, `get <name> PASSWORD --reveal` prints it; never repeat it in chat or a report.
- Link what belongs together with `RELATED_IDS=<registry names or IDs>`, e.g. an order to its customer. A failure then protects both.
- An account or record the user supplied is registered the same way when a test depends on it, with `ORIGIN=supplied`. A failure can then protect it too.
- The application refused the creation → `set <name> NOT_CREATED="<why>"`.
- A value changed through a test → `set <name> FIELD=<new> --reason "<test>"`. The old value is kept.

**4. After the test.**
```bash
python3 $R pass QA_TEST_USER_001 --scenario TC-LOGIN-01
python3 $R fail QA_ORDER_003 --scenario TC-CHK-07 --reason "total 107.99, expected 108.00"
```
A Pass keeps the data `ACTIVE`. A Fail marks the entity and everything related to it `PRESERVED_FOR_REPRODUCTION`. Run it first, before retries, triage or evidence, then follow `test-data-retention §5`.

**5. Connect it to the defect.** `link` when the issue has its ID, and paste the `summary` into the finding: IDs, environment, scenario, relations, and the credentials by name.
```bash
python3 $R link QA_ORDER_003 --defect BUG-1024
python3 $R summary --defect BUG-1024
```
**6. When reproduction is no longer needed** (retest verdict *Fixed*, defect rejected, or triage found no defect), release the data. It becomes `ACTIVE` again; it is not deleted.
```bash
python3 $R release QA_ORDER_003 --defect BUG-1024 --reason "Fixed, retest 2026-01-15"
```
**7. Deletion, only when someone asks for it** (`test-data-retention §7`):
1. `request-delete <names> --reason … --shared yes|no|unknown` checks open defects, use by other tests and dependent entities, and prints the request.
2. Show the request to the user through the coordinator, and wait. No answer means the data stays.
3. `approve <names> --approved-by "<person>" --statement "<their words>"`. Agent names are refused.
4. `check-delete <names>` right before deleting. Anything but exit code 0 means do not delete.
5. Delete exactly those entities through the application, and check that they are gone.
6. `deleted <names> --evidence "<proof>"`. The entry stays.

**8. Close the task.** Both must exit with 0; otherwise fix the cause or list it as a blocker. A raw file (HAR, trace) that `leaks` names is not edited: it stays on the machine, and the report lists it.
```bash
python3 $R verify --execution <task ID>
python3 $R leaks artifacts/reports SQA-Evidence
```

**Automation code.** Before a suite is run, changed or accepted, scan its test folders and CI files:
```bash
python3 .claude/skills/qa-test-data-preservation/scripts/scan_cleanup.py <test folders> <CI files>
```
- `BLOCK`: a destructive call in a teardown, fixture or pipeline cleanup, or a database wipe. The suite is **not run** against an environment whose data matters until that call is taken out or the user authorises it.
- `REVIEW`: a destructive call in a test body, or a helper such as `cleanup()` that does not say what it removes. Read it: a test of the delete function is legitimate under §7 of the policy, and so is unmounting a component.
- **Fix:** split the teardown. Keep the session part, and replace the deletion by registering the entity:

| Instead of | Write |
|---|---|
| `afterEach`: `request.delete('/users/' + id)` and `context.close()` | keep `context.close()`; after creating the user, call the registry's `add` and `confirm` |
| a fixture that deletes after `use()` or `yield` | the fixture registers what it creates and returns it; nothing after `use()` or `yield` but session cleanup |
| `TRUNCATE` or a wiping seed before a suite | unique values per run (`QA_<run>_<agent>_<n>`), so old data does not disturb new tests |
| a pipeline step that removes users or volumes "always" | a step that keeps the registry and the audit log as protected artefacts |

## 5. Validation rules
- An entity counts as registered only when it was read back from the application and `verify` accepts it.
- Data counts as preserved only when its status says so and nobody changed it since the failure.
- A deletion counts as allowed only with exit code 0 of `check-delete`. A person's name typed without their words is not an approval.
- A clean scan is not proof. Also read the fixtures: a helper with an unusual name can escape a text search.

## 6. Dependencies
qa-test-data-agent (datasets, reservations, approved deletions), qa-screenshot-annotation and qa-evidence-naming (evidence of the failure), qa-issue-management (the issue record that names the data), qa-regression-testing (the verdict that releases it), qa-failure-root-cause-analysis (test-data failures).

## 7. Output format
- `.env.test-data.local`: the registry. `artifacts/test-data/audit-log.jsonl`: who changed which status, when and why, without credentials.
- In the report of every task that used test data:
```
| Registry name | Type | ID | Environment | Status | Scenario | Defect |
Test data: created N · reused R · preserved P · released L · deletions requested / approved / done D · verify: OK / problems · leaks: OK / files
```
- In every finding: the output of `summary`.

## 8. Limitations and safety
- **The tool never deletes anything** in the application, and it cannot stop a command that someone runs without it. The policy, the output gate and the automation review do that.
- **It cannot prove who approved.** It records the name and the words given. The coordinator checks them against the user's message.
- The registry holds working credentials in plain text. It stays on the machine that ran the tests, so another machine needs it handed over by the team's own secure channel.
- On production, nothing is created without written authorisation (`universal-qa-rules §7`).
- Data that the environment itself expires or resets (a nightly refresh) cannot be protected here. Record the refresh as a limitation, with the summary needed to build the data again.

## 9. Example
TC-CHK-07: a vendor's order total is wrong.
1. `list` shows no free vendor. `add TEST_USER … --generate PASSWORD`, sign up, then `confirm QA_TEST_USER_001 ID=user_12345`.
2. `add ORDER RELATED_IDS=QA_TEST_USER_001 …`, place the order, then `confirm QA_ORDER_001 ID=ord_881`.
3. The total is 107.99 instead of 108.00. `fail QA_ORDER_001` preserves the order and its vendor. The next attempt uses a new order.
4. The finding becomes BUG-1024: `link`, then `summary` goes into the record. It shows `$QA_TEST_USER_001_PASSWORD`, not the password.
5. Two weeks later the retest logs in as the same vendor, opens the same order and gives *Fixed*: `release`. Both entities stay.
6. The user asks to tidy the environment. Both go into one `request-delete`; the user approves in writing; `check-delete`, delete, `deleted`.

## 10. Quality criteria
- Every entity the task created is in the registry with its real ID, and `verify` exits with 0.
- Every failed test has preserved data, linked to its defect or handed to triage.
- Nothing was deleted, reset or overwritten without the approval of `test-data-retention §7`.
- No credential value is in a report, an issue record or the chat.
- Harmless session cleanup still runs.
