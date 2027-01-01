---
name: sqa-risk-score
description: Use when a security finding needs a class, a severity or a CVSS score - to decide between confirmed vulnerability, potential vulnerability and observation, to calculate a CVSS 3.1 base score with its reasoning, to map it to the project's severity, or when a score in a scanner or earlier report looks wrong.
---

# Skill: Security Risk Scoring

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Purpose and scope
Gives every security finding one class and one defensible severity.
- **In scope:** the five classes of `sqa-security-scope §3`; CVSS 3.1 base vectors with a reason per metric; likelihood × impact where CVSS does not fit; mapping to the project's severity and priority.
- **Not in scope (owner):** proving the finding → the skill that found it. Severity of ordinary bugs → sqa-issue-tracking. CVSS 4.0 → the official FIRST calculator, when the project requires that version.

## 2. When to activate
- After a security check produced a result that is not a plain Pass.
- When two agents rate the same finding differently.
- When a dependency advisory or a scanner brings its own score.

## 3. Required inputs
- The finding: steps, role used, observed effect, control case, data touched.
- Who can reach the entry point, and which account is needed.
- The project's severity scale, when it has one.

**Preconditions:**
- The effect was observed, or the finding is a Potential Vulnerability.
- The facts come from this application. A vendor's score describes the worst case of the component, not this project.

## 4. Workflow
1. **Class first** (`sqa-security-scope §3`). Check the points of `sqa-security-scope §4` one by one. One missing point means Potential Vulnerability.
2. **Choose the scale.** CVSS for technical weaknesses. Likelihood × impact for abuse of valid functions, such as repeating a discount.
3. **Set each metric from a fact,** with one sentence:
   - *Attack Vector:* reachable over the network, or only locally?
   - *Attack Complexity:* does it need conditions the attacker does not control?
   - *Privileges Required:* none, a normal account, or an admin?
   - *User Interaction:* must another person do something?
   - *Scope:* does the effect leave the security authority of the weak component? A script that runs in another user's browser usually does.
   - *Confidentiality, Integrity, Availability:* what was shown, not what is imaginable.
4. **Calculate:**
   ```
   python3 .claude/skills/sqa-risk-score/scripts/cvss31.py table "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N"
   ```
   Fill the *Why* column of the table it prints.
5. **Map.** 9.0–10 Critical, 7.0–8.9 High, 4.0–6.9 Medium, 0.1–3.9 Low. Use the project's scale when it has one, and explain any difference.
6. **Critical or High:** request the independent validation by sqa-checker, and mark the finding "validation pending".

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | A confirmed finding with all facts | Class, vector, score, a reason for each metric |
| Negative | A score without a vector, or a vector with a missing metric | Refused by the tool; nothing is reported |
| Negative | A scanner's "Critical" without an observed effect | Potential Vulnerability, provisional or no score |
| Boundary / edge | Base score 6.9 or 7.0, 8.9 or 9.0 | The band of the exact score; no rounding up "to be safe" |
| Boundary / edge | Two weaknesses that are only serious together | Each is scored alone, and the chain is described and scored separately |
| Boundary / edge | Impact limited to the tester's own data | No impact: Security Observation or not a finding |

## 5. Validation rules
- Every metric has a reason that cites an observation.
- The score is the tool's output, copied with its vector. It is never estimated.
- Severity does not change because a release is near.

**Failure classification:** Confirmed Vulnerability, Potential Vulnerability, Security Observation, Not Reproducible or Blocked. Nothing else, and never two at once.

## 6. Dependencies
Every security skill (the findings), sqa-test-strategy (likelihood × impact), sqa-issue-tracking (severity and priority in the record).

## 7. Output format
```
| ID | Title | Class | OWASP category | Vector | Score | Severity | Validation (done / pending) |
| Metric | Value | Why |
```
**Evidence:** the link from each metric to the request, response or screenshot that supports it.
**Reporting:** the table goes into the Security Findings part of the final report; the vector and the reasons go into the issue record.

## 8. Limitations and safety
- CVSS base measures severity, not the risk to this business. Say so when the two differ.
- The tool calculates the base score of version 3.1 only.
- Scoring never needs another probe. When a fact is missing, the class goes down; the test does not go further.

## 9. Example
A customer reads another customer's invoice by changing its number. Shown with two test accounts.
- Network; no special conditions; a normal account; no interaction; same authority; invoice fully readable; nothing changed.
- `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N` → 6.5 Medium.
- The project rates any leak between customers as High. **Severity: High**, with both values in the report.

## 10. Quality criteria
- Two people with the same facts reach the same vector.
- No confirmed finding without a vector or a stated reason why CVSS does not fit.
- Provisional scores are marked as such everywhere.
