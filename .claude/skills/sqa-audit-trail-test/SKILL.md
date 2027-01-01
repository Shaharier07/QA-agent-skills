---
name: sqa-audit-trail-test
description: Use when an application must show later who did what and when - audit logs, activity history, change history of a record, approval history, admin actions, login history - to test that every important action is recorded, complete, correct, unchangeable and visible only to the right roles.
---

# Skill: Audit Trail Validation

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
Shows whether the history can be trusted when somebody needs it.
- **In scope:** which actions are recorded, the content of an entry, old and new value, time and time zone, automatic and API actions, protection against change, access, search, export, keeping time. Supports OWASP A09:2025.
- **Not in scope (owner):** whether security events are logged at all → sqa-web-security-test. Technical server logs → operations. The record itself → sqa-data-integrity-test.

## 2. When to activate
- Finance, health, HR, administration, approvals, several admins, or a customer who requires a history.
- A change of roles, prices, settings or deletion functions.

## 3. Required inputs
- The list of actions that must be recorded, and the fields of an entry. Without it, ask.
- Who may read and export the history, and how long it is kept.
- Accounts for two acting roles and one that may not read it.

**Preconditions:**
- The actions are done on registered test records.
- To look into storage, read-only access is authorised. Otherwise only the page and the API are tested.

## 4. Workflow
1. **Matrix.** Action × actor × place (page, API, import, job), with what must be recorded.
2. **Before:** note the number and the time of the last entry.
3. **Act** once for each row, and note your own time, account, old and new value.
4. **Compare the entry:** who, what, which record, old value, new value, time with zone, from where.
5. **Failures too:** refused access and failed approval, when the rules ask for it.
6. **Automatic actions** have a recognisable actor such as "system", not the last person who signed in.
7. **Protection.** Look for a way to change or delete an entry in the page and the API, as each role. Try it only on an entry of your own test action, and only when authorised.
8. **After a change of the person:** rename or deactivate the test user. Old entries stay understandable.
9. **Access, search, export.** The wrong role gets nothing. Filters by person, time and record are right, and the export equals the page.
10. **Secrets.** No password, token or full card number in an entry.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Admin changes a price | One entry with person, time, old and new value |
| Positive | The same change through the API or an import | Recorded as well |
| Negative | A change is refused | No "changed" entry, and a "refused" entry when required |
| Negative | Role without permission opens the history | Refused, also through the API |
| Negative | Attempt to change an entry | Not possible |
| Boundary / edge | Saved without a change | The documented behaviour: no entry, or one without differences |
| Boundary / edge | Mass action on 50 records | Each record can be traced |
| Boundary / edge | Two people at the same time, or around midnight | Right order, clear time zone |

## 5. Validation rules
- Compare with your own notes, not with the page that created the entry.
- A missing entry is checked again after the documented delay.
- One entry too many also counts: it makes the history unreliable.

**Failure classification:** a required entry is missing or wrong: **Confirmed bug**. An entry can be changed, or the wrong role can read it: **Confirmed Vulnerability**, hand it to the security lead. No rule for an action: **Question**.

## 6. Dependencies
sqa-permission-test (who may read), sqa-data-integrity-test (record and history agree), sqa-data-exposure-test (secrets in entries), sqa-regression-test, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/audit-trail-<YYYYMMDD>.md`:
```
| Action | Actor | Way (page / API / job) | Expected entry | Found entry | Differences | Status | Bug ID | Evidence |
Can entries be changed? … (by role and way) · keeping time: documented … / seen …
```
**Evidence:** own notes, the entry as text, a combined image of the changed record and its history.
**Reporting:** list the actions without an entry first, because nobody will miss them otherwise.

## 8. Limitations and safety
- Entries of other people are not opened more than needed.
- Protection inside the database can be judged only with access and knowledge of its rights.
- This is no certification under a law or standard.

## 9. Example
A manager raises a credit limit from 1,000 to 5,000 through the mobile app.
- **Expected:** entry with manager, 1,000 → 5,000, time.
- **Actual:** the entry shows only "customer updated", and no values.
- **Status:** Fail, confirmed bug: the change cannot be traced.

## 10. Quality criteria
- Every required action was done and compared, in each way it can be done.
- At least one role that may not read was tested.
- No entry was changed or removed to make the test easier.
