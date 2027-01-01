---
name: sqa-notification-test
description: Use when the application informs people outside the current page - emails, SMS, push messages, in-app notifications, reminders and digests - to test who gets what and when, content and links, languages, user preferences and unsubscribe, duplicates, and failed delivery, with test inboxes only.
---

# Skill: Email & Notification Testing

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
Shows whether the right person gets the right message once, at the right time, and nobody else does.
- **In scope:** triggers, receivers, content, placeholders, links, languages, attachments, preferences, unsubscribe, time of sending, duplicates, failures.
- **Not in scope (owner):** live updates on an open page → sqa-websocket-test. Security of reset links → sqa-login-security-test. Arrival in real spam filters → the mail provider's tools.

## 2. When to activate
- Sign-up, orders, payments, bookings, approvals, reminders, invitations, reports by email.
- A change in templates, preferences, languages, jobs or the provider.

## 3. Required inputs
- The list: event → receivers → channel → template → time.
- Test inboxes, test numbers and test devices, or the capture tool of the test environment.
- Preferences, quiet hours, and languages.

**Preconditions:**
- **Only test receivers.** Before the first event, check that the environment cannot reach real people: a capture tool, a list of permitted receivers, or accounts that all belong to the test. Otherwise Blocked.
- Messages that cost money or go to a partner need permission.

## 4. Workflow
1. **Matrix.** Event × receiver × channel, with the source of each rule.
2. **Trigger** each event through the normal page, with registered data.
3. **Receivers.** The right ones got it, and the others did not. Look at copy fields: no other customer's address.
4. **Content.** Names, numbers, currency, dates and time zone agree with the record. No empty placeholder, no `undefined`. Subject and sender are right.
5. **Links** lead to the right environment and record, ask for sign-in when needed, and work on a phone.
6. **Look.** One wide and one narrow display, dark mode, and the text version. Right-to-left languages with sqa-language-test.
7. **Preferences.** Off means off. Necessary messages such as a receipt still come, as documented. Unsubscribe works without signing in and only for that kind.
8. **Time.** Reminders and digests at the documented moment in the receiver's time zone.
9. **Repeat and failure.** Event twice, retry of a job, an address that does not exist, provider not reachable: no flood, and the main action still works.
10. **In the application:** counter, read and unread, order, and the record behind the notification, also when it no longer exists.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Order placed | One confirmation to the buyer, one to the seller, each with the right content |
| Positive | Language of the receiver differs from the sender | The receiver's language |
| Negative | Channel switched off | No message |
| Negative | The action failed | No success message |
| Negative | Provider not reachable | The order is saved, and the message is sent later or marked as failed |
| Boundary / edge | Very long name, emoji, right-to-left text | Complete and readable |
| Boundary / edge | Status changed twice within a minute | As documented: two messages or one summary |
| Boundary / edge | Address changed shortly before sending | The documented address |

## 5. Validation rules
- "Sent" in the log is not "arrived". Look at the inbox or the capture tool.
- Nothing arrived is a result only after the documented waiting time.
- Compare the content with the stored record, not with the page.

**Failure classification:** wrong receiver or foreign data is a **Confirmed Vulnerability**, hand it to the security lead. Wrong, missing or double: **Confirmed bug**. Delay at the provider: **Non-app failure**.

## 6. Dependencies
sqa-data-integrity-test (record and content), sqa-language-test, sqa-calculation-test (amounts), sqa-data-exposure-test (what may stand in a message), sqa-test-data-registry (test receivers).

## 7. Output format
`artifacts/reports/notifications-<YYYYMMDD>.md`:
```
| Event | Receiver (role) | Channel | Expected | Arrived (time) | Content / links | Status | Bug ID | Evidence |
```
**Evidence:** the message with its header lines as a file, a screenshot of its display, and the record it belongs to. Codes and links with tokens are named by variable.
**Reporting:** matrix with every cell, also those where correctly nothing arrived.

## 8. Limitations and safety
- Never a message to real customers, colleagues or partners.
- Mail programs differ. Name those that were used.
- Inboxes and messages are kept as evidence.

## 9. Example
The order changes to "sent". Expected: one message to the buyer in Bangla.
- **Actual:** two messages, in English, 40 seconds apart. The job ran twice.
- **Status:** Fail, two confirmed bugs: duplicate sending and wrong language.

## 10. Quality criteria
- Every event in scope has at least one receiver who must get it, and one who must not.
- Content was compared with the stored record.
- No real person received anything.
