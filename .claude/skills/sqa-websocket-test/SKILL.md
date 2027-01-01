---
name: sqa-websocket-test
description: Use when an application updates live - chat, notifications, live prices, tracking, dashboards, presence, collaborative editing - over WebSocket, server-sent events or polling, to test connection and sign-in, message format, order and duplicates, reconnect without lost messages, and who receives what.
---

# Skill: WebSocket & Real-Time Testing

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
Shows whether live messages reach the right people, once, in the right order, also after a lost connection.
- **In scope:** connecting, signing in on the connection, subscriptions, message format, order, duplicates, reconnecting, several tabs, end of the session, fallback to polling.
- **Not in scope (owner):** whether the value is right everywhere afterwards → sqa-data-integrity-test. Push messages and emails → sqa-notification-test. Many connections → load testing, not done by this team.

## 2. When to activate
- Any part of the page that changes without a reload.
- "Messages are missing", "messages come twice", "the status only changes after a refresh".

## 3. Required inputs
- Channels or events, with their content, sender and receivers.
- Two or more test accounts, and two clients at the same time.
- The rules: must a message arrive later when the receiver was offline? In which order?

**Preconditions:**
- The session's browser tool can show the connection and its messages. Otherwise only the visible effect is tested, and the rest is Blocked.
- To test foreign channels, `access-control` is authorised (`sqa-security-scope §1`).

## 4. Workflow
1. **Find the connections** in the network panel: address, protocol, `wss` instead of `ws`, heartbeat, subscriptions.
2. **Normal path.** Client A causes an event, client B shows it without a reload. Note both times.
3. **Format.** Compare the messages with the documentation, or write down the observed format as observed.
4. **Order and duplicates.** Send numbered events quickly one after the other, 10 by default. B shows each once and in order.
5. **Lost connection.** Cut B's network, cause events, connect again. B catches up or reloads the current state. Nothing stays old without a hint.
6. **Sign-in.** Connect without a token and with an expired one. After logout the connection ends, and no more messages arrive.
7. **Receivers.** B subscribes to a channel that belongs to another user or tenant. It is refused. Use test accounts only.
8. **Several tabs and devices:** each shows the event once, and "read" is read everywhere.
9. **Long rest.** A sleeping tab or device recovers. A page that is closed leaves no connection behind.
10. **Sent by the client:** an unknown type, an over-long text, and markup as in sqa-injection-test when that is authorised.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Event for a connected receiver | Shown once, within the documented time |
| Positive | Reconnect after 30 seconds | Current state, nothing missing |
| Negative | No token or an expired one | Refused or closed |
| Negative | Foreign channel | Refused, and no message arrives |
| Negative | Unknown or broken message | Ignored, and the page works on |
| Boundary / edge | Event at the moment of connecting | Shown once: not lost, not twice |
| Boundary / edge | The network changes, such as Wi-Fi to mobile | Reconnects by itself |
| Boundary / edge | Server restart, when authorised | All clients connect again, with growing waiting times |

## 5. Validation rules
- Compare what arrived on the connection with what the page shows. They fail separately.
- A time has a start and an end on the same clock, or is called approximate.
- After every reconnect compare with the server's state, through a reload.

**Failure classification:** lost, doubled or wrongly ordered messages with a visible effect: **Confirmed bug**. Messages of others received: **Confirmed Vulnerability**, hand it to the security lead. Slow without a documented limit: **Observation**.

## 6. Dependencies
sqa-data-integrity-test (state after the event), sqa-contract-test (format), sqa-session-security-test (end of session), sqa-tenant-isolation-test (receivers), sqa-performance-test (times), sqa-test-data-registry.

## 7. Output format
`artifacts/reports/realtime-<YYYYMMDD>.md`:
```
| Channel / event | Sender | Receiver | Case | Sent / received / shown | Order | Delay | Status | Bug ID | Evidence |
```
**Evidence:** the messages as text, with tokens named by variable, both clients in one combined image, and the time of each step.
**Reporting:** state the number of events and the conditions of the connection.

## 8. Limitations and safety
- A handful of connections, never a mass of them.
- Short losses can be rare. Give the number of attempts.
- In Testing Mode no client script is written. The session's browser tool is used.

## 9. Example
A customer writes 10 messages in a support chat while the agent's network is off for 20 seconds.
- **Expected:** after reconnecting the agent sees all 10 in order.
- **Actual:** messages 4 to 7 are missing until the page is reloaded.
- **Status:** Fail, confirmed bug. Reproduced 3 of 3.

## 10. Quality criteria
- Each event type has a normal case and a case with a lost connection.
- Every receiver rule was tested with an account that must not receive.
- Messages on the connection and on the page were compared.
