---
name: sqa-threat-model
description: Use when a security assessment is being prepared or its scope is being decided - before any security check runs, for a new feature that handles access, money, personal data, uploads or integrations, when asked "what could an attacker do here", when security tests must be chosen and prioritised, or when the authorised security scope has to be written down and checked. Also owns the scope gate that every security check runs first.
---

# Skill: Threat Modeling & Security Scope

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Purpose and scope
Decides which security checks are worth running, and proves that each one is allowed.
- **In scope:** assets, roles, entry points and trust boundaries; threats with a risk level; the security test plan; the scope file and its gate `security_scope.py`.
- **Not in scope (owner):** running the checks → the security skills named in the plan. CVSS scores of findings → sqa-risk-score. Risk levels of features in general → sqa-test-strategy.

## 2. When to activate
- First step of every security assessment, full or partial.
- A feature that adds a role, a payment, personal data, a file upload, a public endpoint or a third-party integration.
- The scope changes: a new host, environment or check category.

## 3. Required inputs
- The user's authorisation, in their words: hosts, environments, categories, last valid day (`sqa-security-scope §1`).
- The Project Context Report, the roles, the page and endpoint inventories when they exist.
- Business rules for money, limits and approvals; the list of integrations.

**Preconditions:**
- The environment of every host is known. An unknown environment is treated as production.
- Without an authorisation, the model and the plan may still be written from documents. Nothing is sent to a host.

## 4. Workflow
1. **Record the scope.** The coordinator runs `init`, fills in only what the user said, then `validate` and `list`. Show the user the `list` output when anything was unclear.
   ```
   python3 .claude/skills/sqa-threat-model/scripts/security_scope.py init
   python3 .claude/skills/sqa-threat-model/scripts/security_scope.py check --url <URL> --category passive --agent <name>
   ```
   Exit code 0 allows the check. 1 denies it. 2 means there is no usable scope, which also denies it.
   **Exclusions:** the gate blocks an excluded path and everything below it. It cannot know that `/api/billing/export` does the same as `/billing/export`. Ask the user which other routes, links and jobs reach an excluded function, and add them.
2. **Assets.** List what is worth protecting: accounts, money, personal data, documents, admin functions, secrets, availability.
3. **Actors.** Anonymous visitor, each role, another tenant, a former user, a partner system. Note what each may do.
4. **Entry points.** Pages, endpoints, uploads, imports, webhooks, links in emails, deep links, scheduled jobs, admin tools.
5. **Trust boundaries.** Where data crosses from browser to server, role to role, tenant to tenant, or system to system.
6. **Threats per entry point.** Ask the six STRIDE questions: pretending to be someone, changing data, denying an action, reading data, blocking a service, gaining rights. Blocking a service is assessed on paper only, never tested.
7. **Risk.** Likelihood × impact as in sqa-test-strategy §4.1. Say what the value is based on.
8. **Map to checks.** One row per threat: the check, the skill, the agent, the scope category, and whether the gate allows it. Every page or endpoint × check type has one owner.
9. **Cut.** Drop checks that do not fit the application, with the reason. A static site needs no session tests.

**Scenarios** (a menu: take those the application needs):

| Type | Scenario | Expected result |
|---|---|---|
| Positive | A host and category in the scope | The gate allows it and logs the decision |
| Negative | A host, port, path or category that is not listed | The gate denies it; the check is Blocked |
| Negative | No scope file, a broken one, or an expired one | Everything is denied |
| Boundary / edge | A redirect from an allowed host to another host | The new host is checked again before it is followed |
| Boundary / edge | One server hosts two products, only one in scope | `paths` limits the scope; the other product is denied |
| Boundary / edge | The user says "test everything" | Ask for hosts, environments and categories; "everything" is not a scope |

## 5. Validation rules
- Every threat names an entry point and an asset that really exist in this application.
- Every high-risk threat has a check, or a written reason why it has none.
- A threat is not a finding. Nothing in the model is reported as a vulnerability.

**Failure classification:** a denied or unauthorised check is **Blocked**, with what the user would have to authorise. A threat without a safe way to test it is a **gap** in the report.

## 6. Dependencies
sqa-test-strategy (risk levels), sqa-page-coverage and sqa-api-test (inventories), and every security skill, which runs the gate of this skill.

## 7. Output format
`artifacts/reports/threat-model-<YYYYMMDD>.md`:
```
Scope: authorised by … on … until … · hosts and categories · not authorised: …
| Threat ID | Actor | Entry point | Asset | Threat | Likelihood | Impact | Risk | Based on |
| Threat ID | Check | Skill | Agent | Category | Gate | Reason when not run |
```
**Evidence:** the scope file, its log `security-scope.json.log`, and the source of every assumption.
**Reporting:** the lead puts the model's high risks and the unauthorised categories into the security section of the final report.

## 8. Limitations and safety
- The gate checks a URL against the recorded scope. It cannot see what a tool sends afterwards, so the agent stays responsible for every request.
- It does not judge whether the person was entitled to authorise the test. Ask when there is doubt.
- A model is only as good as its inputs. List what was not known.

## 9. Example
Shop with vendors, sandbox payments, and product images uploaded by vendors.
- **Threat T3:** a vendor changes another vendor's price through the product endpoint. Likelihood 2, impact 3, risk 6 (High).
- **Check:** object-level access with two vendor accounts · sqa-permission-test · `access-control` · gate: allowed for the staging host.
- **Threat T7:** card data is read at the payment provider. **Not tested:** third party; only the shop's handling of the sandbox reply is checked.

## 10. Quality criteria
- The scope file holds the user's words, and nothing the user did not say.
- Every planned check has a gate result.
- High risks come first in the plan, and the dropped checks are listed with reasons.
