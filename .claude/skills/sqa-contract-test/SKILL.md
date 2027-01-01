---
name: sqa-contract-test
description: Use when two systems depend on each other and a change on one side could break the other - comparing an API with its specification and with what its consumers really use, finding breaking changes between two versions, or checking webhooks and partner integrations against their agreed format.
---

# Skill: Integration & Contract Testing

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
Shows whether provider and consumer still agree, before users notice.
- **In scope:** the contract as a document, the real behaviour, what consumers use; breaking changes between versions; webhooks in both directions; versions, optional fields, error formats.
- **Not in scope (owner):** whether one endpoint answers correctly → sqa-api-test. The same value on all screens → sqa-data-integrity-test. Attacks on the API → sqa-api-security-test.

## 2. When to activate
- Several clients (web, mobile, partner) use one API, or services call each other.
- An API version changes, a mobile app stays in use for a long time, or a partner announces a change.

## 3. Required inputs
- The contract: OpenAPI, GraphQL schema, event format or partner documentation, for the old and the new version.
- The consumers, with the fields they use, from their code or from recorded traffic.
- Example messages without real personal data.

**Preconditions:**
- It is agreed which document counts when document and behaviour differ. Otherwise each difference is a Question.
- Partner systems are reached only through their sandbox.

## 4. Workflow
1. **Pairs.** List provider → consumer, with protocol, version and direction.
2. **Contract against reality.** Compare recorded answers with the document: fields, types, required, empty allowed, lists of values, date formats, status codes, error format.
3. **Use.** For each consumer, list the fields it reads and the values it knows.
4. **Compare versions.** A change is *breaking* when a field that is used disappears, changes its type or meaning, becomes required in a request, or may newly be empty; when a value or an error code changes; or when a limit gets smaller.
5. **Old client, new server.** Run the core flows of the oldest supported client version.
6. **Tolerance.** Consumers ignore unknown fields and cope with an unknown value in a list.
7. **Webhooks that arrive:** correct signature, wrong signature, repeated message, wrong order, unknown type, late arrival.
8. **Webhooks that are sent:** content as documented, retry after an error of the receiver, and no endless retry.
9. **Agreement.** Every breaking change has a new version, a transition time, or the consent of the consumer's owner.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Documented request and answer | They match in every field |
| Positive | A new optional field in the answer | Old clients work on |
| Negative | A used field is missing | Found before the release, as a breaking change |
| Negative | Webhook with a wrong signature | 401 or 403, and nothing stored |
| Boundary / edge | The same webhook twice | Processed once |
| Boundary / edge | "Paid" arrives before "created" | Correct final state |
| Boundary / edge | New value in a list of statuses | Neutral display, no crash |
| Boundary / edge | `null`, empty text and missing field | Treated as documented, each on its own |

## 5. Validation rules
- A difference between document and behaviour is one finding. Who must change is decided by the owners.
- "Nobody uses this field" needs proof from every consumer.
- Without the consumer's code or traffic, its use is unknown. Say so.

**Failure classification:** a supported client breaks: **Confirmed bug**. Document and behaviour differ without an effect: **Observation**. A change at a partner: **Non-app failure**, with its effect on this application.

## 6. Dependencies
sqa-api-test (inventory, recorded answers), sqa-websocket-test (message formats), sqa-data-integrity-test, sqa-regression-test (flows of old clients), sqa-test-data-registry.

## 7. Output format
`artifacts/reports/contract-<YYYYMMDD>.md`:
```
| Provider | Consumer (version) | Item | Document | Behaviour | Used by the consumer? | Breaking? | Status | Bug ID | Evidence |
Not checked consumers: … (reason)
```
**Evidence:** both versions of the contract, example messages as text, and a screenshot of the client when it breaks.
**Reporting:** breaking changes first, each with the clients it affects.

## 8. Limitations and safety
- Recorded traffic shows only what was used during the recording.
- Real messages of customers are not used as examples.
- In Testing Mode no contract test code is written (`sqa-testing-modes §2`). A contract test in the pipeline is a recommendation.

## 9. Example
Version 2 returns `price` as text instead of a number. The web application converts it. The mobile app 3.1, still supported, shows 0.
- **Breaking:** yes, the type of a used field changed.
- **Status:** Fail, confirmed bug for the mobile app 3.1, with the answer and the screen as evidence.

## 10. Quality criteria
- Every supported consumer is in the table, or listed as not checked.
- Each change between versions is judged breaking or not, with the reason.
- Repeated, late and unordered messages were tried for every webhook.
