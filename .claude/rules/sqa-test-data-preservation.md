# SQA test data preservation rules

> **Permanent rule:** "A test execution is not permission to delete test data. Test data must remain available for debugging, defect investigation, regression testing, and future bug reproduction. Preserve first, clean up only with explicit authorization."

These rules apply to every QA skill, every agent and a main session doing QA work, in every mode (`sqa-testing-modes §1`), and to the automation code they write, change, review or run.
- Owner of the procedure and its tools: `sqa-test-data-registry`. Owner of the datasets and reservations: sqa-test-data-manager.
- They override any instruction in a skill, an agent, a script or a pipeline that removes test data after a test.
- Other files cite a section here as `sqa-test-data-preservation §<n>`.

**Test data** means every entity that testing creates or uses: users, customers, admins, profiles, transactions, orders, applications, subscriptions, uploaded documents, API-created resources, database records, and anything else with an identity in the application.

## 1. No automatic deletion
Nobody deletes, resets or overwrites test data on their own initiative, whether the test passed or failed. Without the approval of §7, never:
- delete or deactivate a test user or account after a test;
- send a DELETE request, or use a delete action in the UI, to clean up;
- run a database `DELETE`, `DROP`, `TRUNCATE`, reset, wipe or destructive script;
- delete records in a teardown, `afterEach`, `afterAll`, fixture cleanup, collection script or pipeline cleanup;
- treat data as disposable because an automated test created it.

## 2. What may still be cleaned up
Session cleanup stays. It is needed, and it holds no business data.

| Harmless: keep it | Destructive: needs §7 |
|---|---|
| Closing browsers, pages, contexts, drivers and connections | Deleting users, accounts, orders, documents or any other entity |
| Clearing cookies, local storage and caches of the test client; logging out | DELETE requests, and helpers that send them |
| Removing mocks, routes, listeners and timers | Database deletes, truncates, drops, resets, seeds that wipe first |
| Removing temporary files the run made on the test machine, when they are not evidence | Removing volumes or databases that hold test data |

Teardown code is therefore separated, never removed wholesale. Restoring a changed value is a third case: §8.

## 3. Registry
Every entity QA creates is registered in **`.env.test-data.local`** at the root of the project under test. When the project has its own convention for local environment files, the coordinator records that file in `run-context.md`, and it is used instead. The project's `.env` is never the registry.

**Order of work:** CREATE → SAVE TO ENV → VERIFY → TEST → PRESERVE → REUSE.
1. **Look first.** Read the registry before creating anything, and reuse a registered entity that fits.
2. **No registry, no creation.** If the file is missing, read-only or locked, stop creating data, and report the affected work as Blocked.
3. **Register** each entity as you create it, and each supplied account a test depends on; read its real ID back from the application, and check that the stored entry is readable.
4. **Names:** `QA_<TYPE>_<NNN>_<FIELD>`, e.g. `QA_TEST_USER_001_EMAIL`. The number comes from the tool, so parallel agents never collide.
5. **Fields,** when the entity has them:
   - *identity:* ID, username, email, customer, account and client IDs, realm, tenant, organization, role, account status, related entity IDs;
   - *origin:* environment, base URL, creation time, test scenario, test execution ID (the task ID);
   - *state:* status (§4), defect ID, preservation reason, who reserved it.
6. **Never remove an entry** or a variable, not even for an entity that is inactive or deleted. A changed value keeps its previous one.
7. **Written only through the tool** `test_data_registry.py`: it locks, replaces the file atomically and writes the audit log, so every agent may write its own entities. Nobody edits the file by hand.
8. **Local only:** ignored by git, readable only by its owner, never committed, uploaded or attached.

## 4. Statuses
| Status | Meaning | Set when |
|---|---|---|
| `CREATED` | Registered; not yet read back from the application | on registration |
| `ACTIVE` | Exists and was read back; kept, and reusable when nobody reserved it | after the read-back; stays after a Pass |
| `FAILED_TEST_DATA` | A test using it failed | at the moment of failure |
| `PRESERVED_FOR_REPRODUCTION` | Needed to reproduce a failure or defect; kept unchanged | right after a failure (§5) |
| `PENDING_APPROVAL_FOR_DELETION` | Someone asked for its deletion | the request of §7 |
| `APPROVED_FOR_DELETION` | A person approved it | the approval of §7 |
| `DELETED_WITH_AUDIT` | Gone from the application; the entry stays | after the approved deletion |

## 5. When a test fails
At once, before anything else changes the data, and before the cause is known:
1. Stop every cleanup that would touch it.
2. Mark the entities the test used, and those related to them, `PRESERVED_FOR_REPRODUCTION`, with the reason.
3. Leave them as the failure left them: no retry on the same record, no correction, no reset. Further attempts use new entities.
4. Capture the evidence (`sqa-evidence-integrity §1` step 4 and §4), with the entity IDs and the environment.
5. Write the reproduction data summary into the finding.
6. When the issue gets its ID, link the data to it, and name the registry entries in the issue record.

The data stays unchanged until the reproduction requirement is resolved: the defect is verified as fixed or rejected, or triage finds that no defect needs it. It then returns to `ACTIVE`. It is still not deleted.

## 6. Credentials
Passwords, tokens, keys and other secrets of test data are stored in the registry and nowhere else.
- **Reports, issue records, logs, terminal output and chat name the variable,** e.g. `$QA_TEST_USER_001_PASSWORD`, and never write the value. The name leads to the exact value, so nothing is lost and nothing is masked: no asterisks, no placeholder.
- **Every other value** in text evidence stays exactly as recorded, personal data included (`sqa-evidence-integrity §4`).
- **Screenshots** follow `sqa-evidence-integrity §5` without exception: nothing in them is ever covered or changed. Capture before a password is revealed, and never open a "show password" control for a screenshot. When a visible credential is itself the defect, the image stays as it is.
- **Raw files** that a tool saved (HAR, trace, runner log) are never edited. One that holds a credential stays on the machine and is not uploaded or attached.
- **A credential found in the application** (e.g. a key exposed in a response) is evidence of a defect: register its value as a credential field, and name the variable in the issue.

## 7. Deletion
Deletion happens only on request, never as a step of a test run. All of these must hold:
1. **A person approved it explicitly,** for these entities. The approval is quoted in `run-context.md` and in the audit log. No agent, sqa-lead and sqa-manager included, and no script or pipeline can give it. Silence, a general "clean up afterwards" in a test plan, or permission to write is not an approval.
2. **No open defect or reproduction requirement** needs the entity.
3. **No other test uses it,** including the active regression tests and the security regression set, and no other entity depends on it.
4. **The person was told whether the environment is shared,** and what depends on the data.
5. **It is recorded** in the audit log, with proof that it is gone.

Without an approval the data is preserved, and the work goes on.

**Testing the delete function itself** is a test, not a cleanup, but it still destroys data. It needs the user's authorisation in `run-context.md` (asked once, with the others), and runs only on an entity created for that check, through the same steps. Without it, the check stops at the confirmation dialog and is reported as *confirm-only*, and the deletion itself as Blocked (reason: no deletion authorisation).

## 8. Restoring changed values
- **Shared settings, roles and permissions** that others depend on are restored to the recorded original value (`sqa-core-rules §7`). When the test failed, the failing state is recorded and captured first.
- **QA's own records** are not reset. After a Pass, a value is changed back only when a later test needs it. After a Fail, the record stays as it is (§5).
- **Pre-existing data** is never used for destructive or state-changing tests when a self-created entity can serve.

## 9. Who does what
| Phase | Duty |
|---|---|
| Orchestration | Runs `init` before any data is created; records the registry path and the deletion authorisations in `run-context.md`; asks the user for approvals; returns an output that breaks these rules |
| 02 Planning & design | The plan reuses registered entities and has no cleanup step that deletes. sqa-test-data-manager provisions, registers and reserves, and is the only agent that carries out an approved deletion outside a delete-function test |
| 03 Readiness | Checks that the registry is usable (§3) and that the registered entities the plan needs still exist |
| 04–05 Execution | Look, register, read back, mark Pass or Fail, preserve (§3, §5) |
| 06 Evidence & quality | Checks that failed tests have preserved, linked data and that no credential is written out; automation review treats destructive cleanup as a Blocker |
| 07 Defect triage | Works on the preserved data without changing it; the issue record names the registry entries |
| 08 Regression & retesting | Retests with the original entities. A step that would change them uses a new entity, unless the defect shows only on the original. Releases the data after a *Fixed* verdict |
