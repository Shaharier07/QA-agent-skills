---
name: sqa-data-migration-test
description: Use when data moves or changes its structure - a schema migration, an import from an old system, a merge, a data correction script, a new database or provider, or a changed meaning of fields - to show that nothing was lost, doubled or altered, that old records still work, and that a way back exists.
---

# Skill: Data Migration Testing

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
Shows that after a migration every record is there, once, with the right meaning.
- **In scope:** counts, sums, field values, relations, files, formats, default values for new fields, rejected records, repeated runs, way back, and old records in the new application.
- **Not in scope (owner):** writing or running the migration → the developers. Daily consistency between screens → sqa-data-integrity-test. Restore from a backup → sqa-backup-recovery-test.

## 2. When to activate
- The build holds a schema or data change, or an import from another system.
- After a correction script for existing data.

## 3. Required inputs
- The mapping: old field → new field, with rules, defaults and what is left out on purpose.
- Read access before and after, or exports of both states. Both are read-only.
- A test environment with realistic data, and the migration's log.

**Preconditions:**
- **A snapshot from before exists.** Without it there is no comparison, and the check is Blocked.
- The migration is run by its owner, in a test environment first.
- Nobody writes to the data between the snapshot and the migration, or those changes are listed.

## 4. Workflow
1. **Read the mapping.** Each field without a rule is a Question.
2. **Choose the evidence:** counts per table and status, sums of money and quantity fields, and a sample with all special cases.
3. **Snapshot before:** numbers, sample and a checksum per record of the sample, saved as files.
4. **Migration** by its owner. Save the log with start, end, warnings and rejected records.
5. **Compare counts:** old = new + rejected + left out on purpose. Every difference has an explanation.
6. **Compare values** of the sample field by field, and the sums completely.
7. **Special cases:** empty values, maximum lengths, emoji, Arabic and Bangla text, apostrophes, dates around time changes, time zones, decimals, negative amounts, inactive users, old statuses.
8. **Relations and files:** no child without a parent; each file opens.
9. **Use it.** Open, change and save old records in the new application. Sign in with an old user. Compare an old report with the earlier export.
10. **Second run and way back,** in the test environment: a repeated run creates no duplicates, and the documented way back leads to the earlier numbers.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Complete migration with realistic data | Counts and sums explained without a gap |
| Positive | An old record is edited in the new application | Saved, and other fields unchanged |
| Negative | A record that breaks a new rule | Listed as rejected, not dropped in silence |
| Negative | The migration stops in the middle | Clear state, with a safe repeat or way back |
| Boundary / edge | Value at the old maximum length | Complete, not cut |
| Boundary / edge | Empty against missing against zero | Keep their different meanings |
| Boundary / edge | Date at midnight or at a time change | The same moment as before |
| Boundary / edge | Two old records that become one | The documented rule decides, and nothing is lost |

## 5. Validation rules
- Equal counts do not prove equal content. Compare sums and values as well.
- The mapping is the source of the expected result, not the new screen.
- A sample says how it was chosen and how large it was.

**Failure classification:** lost, doubled or changed data is a **Confirmed bug**, as a rule Critical. A difference without a rule is a **Question**. Wrong data that was already wrong before is an **Observation** about the old system.

## 6. Dependencies
sqa-data-integrity-test (relations, screens), sqa-calculation-test (sums and rounding), sqa-regression-test (the features that use the data), sqa-test-data-registry (the sample is preserved).

## 7. Output format
`artifacts/reports/data-migration-<YYYYMMDD>.md`:
```
| Table / entity | Old count | New count | Rejected | Left out | Unexplained |
| Record | Field | Old value | Rule | Expected | New value | Status | Bug ID | Evidence |
Second run: … · way back: … · duration: …
```
**Evidence:** the snapshot files, the queries with their results, the migration log, and a combined image of one record before and after.
**Reporting:** the unexplained column comes first. A release needs it to be zero.

## 8. Limitations and safety
- Queries read only, with a filter and a limit on shared systems.
- Real data in the snapshot stays local.
- The production migration itself is checked only with read access and written authorisation.

## 9. Example
Amounts change from decimals to whole cents.
- **Counts:** 1,204 = 1,204. **Sum before:** 88,310.45. **After:** 8,831,041 cents.
- **Difference:** 4 cents, from four records with three decimals that were cut instead of rounded.
- **Status:** Fail, confirmed bug, with the four record IDs as evidence.

## 10. Quality criteria
- Each table of the mapping has counts, and each money field has a sum.
- Every difference is explained by a rule, or is an issue.
- A second run and the way back were tried, or are listed as not executed.
