---
name: sqa-backup-recovery-test
description: Use when it must be shown that data can really be restored - database and file backups, restore into a separate environment, completeness and correctness after the restore, recovery time and accepted data loss, or a disaster recovery drill that the owner runs - and when a plan exists on paper but was never tried.
---

# Skill: Backup & Recovery Testing

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
A backup is only worth something after a restore. This skill checks the restore.
- **In scope:** existence, age and completeness of backups; restore into a separate environment; comparison after the restore; recovery time (RTO) and data loss (RPO) against the target; observing a disaster recovery drill.
- **Not in scope (owner):** making or changing backups → the operations team. Data moved between versions → sqa-data-migration-test. Short interruptions → sqa-reliability-test.

## 2. When to activate
- Before the first release, after a change of database, hosting or storage, and when the last restore test is old.
- When the owner plans a recovery drill and wants it checked.

## 3. Required inputs
- What is backed up, how often, where, and for how long it is kept.
- The targets: how long recovery may take and how much data may be lost.
- A separate environment for the restore, and the person who carries it out or gives access.

**Preconditions:**
- **Never restore into an environment that is in use.** A restore overwrites data. The target is empty and separate, and the user confirmed it in writing.
- The backup may hold real personal data. The user decides who may see the restored copy.
- Without these, only the document review runs, and the rest is Blocked.

## 4. Workflow
1. **Read the plan.** Scope, interval, storage place, encryption, responsible person, last successful restore. Gaps are Questions.
2. **Check the list of backups:** latest time, size compared with earlier ones, failed runs. Read-only.
3. **Mark before.** Create registered test records, including a file and a relation, and note counts and sums of the main tables. Wait for the next backup, or ask for one.
4. **Mark after.** Create one more record after the backup. It should be missing after the restore, which shows the real data loss.
5. **Restore** into the separate environment. The responsible person does it, or you with written permission for that target. Measure the time from the decision to the first successful sign-in.
6. **Compare:** counts, sums, relations, the marked records, files that open, sign-in, one core flow.
7. **Side effects.** The restored copy sends no emails, runs no jobs and calls no partner.
8. **Targets.** Compare measured time and loss with RTO and RPO.
9. **Drill,** when the owner runs one: observe, note times and manual steps, and check the result with step 6. This team never causes the outage.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Restore of the latest backup into an empty environment | Counts, sums and marked records agree |
| Positive | Restore of one older state within the keeping time | The state of that day |
| Negative | Damaged or incomplete backup, as a copy | The restore stops with a clear error |
| Negative | The key for an encrypted backup is missing | Discovered in the test, and reported as a risk |
| Boundary / edge | Backup during running writes | No half-written relation |
| Boundary / edge | Files and database from different times | Differences are known and documented |
| Boundary / edge | Oldest backup that should still exist | It exists and can be read |

## 5. Validation rules
- "The backup job was successful" is no proof. Only a restore with a comparison is.
- Compare with numbers written down before the backup, not with the live system afterwards.
- A time measured on a small test database does not hold for production. Name the size.

**Failure classification:** missing or wrong data after the restore is a **Confirmed bug**, as a rule Critical. A missed target is a **Confirmed bug** when the target is documented. No restore possible is **Blocked**, and a release risk.

## 6. Dependencies
sqa-data-integrity-test (relations, counts), sqa-data-migration-test (the same comparison method), sqa-test-data-registry (marked records), sqa-root-cause.

## 7. Output format
`artifacts/reports/backup-recovery-<YYYYMMDD>.md`:
```
Backup of … · size … · restored to … by … · RTO target / measured · RPO target / measured
| Item | Before the backup | After the restore | Same? | Status | Bug ID | Evidence |
Manual steps needed: … · not restorable: …
```
**Evidence:** the restore log, the numbers before and after as query results, and screenshots of the marked record in both environments.
**Reporting:** say clearly which backup was restored and where. "Backups work" is valid for that backup only.

## 8. Limitations and safety
- Never in production, never over existing data, never a backup deleted.
- The registry entries of the marked records stay valid for the original environment.
- Failover between servers or regions can only be observed in a drill of the owner.

## 9. Example
Nightly backup, target: 2 hours, at most 24 hours of loss. Restore into an empty staging database took 47 minutes.
- **Same:** 12 tables in count and sum; the marked order with 3 items.
- **Different:** the marked product image is missing. Files are not part of the backup.
- **Status:** Fail, confirmed bug, Critical: pictures cannot be recovered.

## 10. Quality criteria
- A real restore took place, or the result is Blocked, never Pass.
- The comparison covers counts, sums, relations, files and one flow.
- The environment in use was never touched.
