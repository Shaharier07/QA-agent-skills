---
name: sqa-secret-scan
description: Use when passwords, API keys, tokens, private keys or connection strings may have been written into source code, configuration, Git history, front-end bundles, mobile packages, logs or test files - before publishing a repository, in a security assessment, or after a suspected leak. Values are never printed.
---

# Skill: Secrets Detection

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Purpose and scope
Finds secrets in places where they do not belong, without spreading them further.
- **In scope:** source, configuration, example files, Git history, build output, public bundles, logs and reports of the project.
- **Not in scope (owner):** the test-data registry and its credentials → sqa-test-data-registry (`leaks`). Sensitive data of users → sqa-data-exposure-test. Replacing a secret → its owner.

## 2. When to activate
- Before a repository becomes public or a build is handed over; in every security assessment with access to the files.
- After a report of a leak, or when a real `.env` was committed.

## 3. Required inputs
- Read access to the project, and to its Git history when allowed.
- Which keys are public by design, such as a publishable key of a map or payment service.

**Preconditions:**
- The user gave these files. Nothing else on the machine is searched.
- Output goes to a local report, not into a public place.

## 4. Workflow
1. **Scan the files** that are in Git or could be committed:
   ```
   python3 .claude/skills/sqa-secret-scan/scripts/scan_secrets.py <project folder>
   ```
   It prints file, line, type, variable name and length, never the value. Exit code 1 means findings, 2 means something could not be scanned.
2. **Scan the history** with `--history <number of commits>`. A secret that was removed later is still readable there.
3. **Read the "not scanned" list.** Look at binary and large files another way, or report them as not checked.
4. **Check the bundle:** the files the browser or the app package receives. A server key there is public.
5. **Is `.env` ignored by Git,** and does the example file hold only placeholders?
6. **Judge each hit** by its surroundings: a real secret, a public key by design, or a test value? Run the scan with `--context 5`: it shows the lines around the hit with every possible value cut out. Do not open the file at that place, because its content would stay in the session log. Do not copy the value anywhere.
7. **Never try it.** Whether a key still works is answered by its owner.
8. **Recommend:** replace the secret first, then remove it from the code, then decide about the history. Removing it from the code alone helps nobody.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Values read from the environment, placeholders in the example file | No finding |
| Negative | A live key in source | Finding with file, line and type |
| Negative | A key removed three commits ago | Finding in the history |
| Negative | A private key file in Git | Finding |
| Boundary / edge | Public key by design | Listed as checked and accepted, with the reason |
| Boundary / edge | Local `.env` that Git ignores | Not a finding, and it is not opened |
| Boundary / edge | A long random value that is a hash or a test ID | Judged by context, and listed as a false alarm |

## 5. Validation rules
- A pattern match is a sign. Context decides.
- "No secrets found" always comes with the number of files scanned and the list of those that were not.
- The report holds no value, no part of a value, and no screenshot of one.

**Failure classification:** a real secret that others can read is a **Confirmed Vulnerability**; its presence is the effect, and its use is not tested. Unclear: **Potential Vulnerability**. A weak habit without a secret, such as a missing `.gitignore` entry: **Security Observation**.

## 6. Dependencies
sqa-test-data-registry (registry and `leaks`), sqa-dependency-check (same files), sqa-data-exposure-test (bundle in the browser), sqa-risk-score.

## 7. Output format
`artifacts/reports/secrets-<YYYYMMDD>.md`:
```
Scanned: … files · history: … commits · not scanned: … (list)
| File and line / commit | Type | Variable | Who can read it | Judgement | Class | Action for the owner |
```
**Evidence:** file, line, commit and type. That is enough to find it, and it repeats nothing.
**Reporting:** real secrets go to the user at once, before the report.

## 8. Limitations and safety
- Reading the project's own files needs no host scope. Never try whether a found secret works, and never write its value (`sqa-security-scope §6`).
- Patterns find known kinds of secrets. An ordinary word used as a password in a sentence stays undetected.
- The history of Git is never rewritten by this skill.
- Ignored files are not read, to keep local credentials out of the output.

## 9. Example
```
config/services.php:14: Stripe live key (32 characters)
history 3f2a91c .env: hard-coded credential in DB_PASSWORD (18 characters)
```
- **First hit:** server key in a repository that five people can read. Confirmed Vulnerability. The owner replaces it and moves it to the environment.
- **Second hit:** the file was removed later, but the password is still in the history. The owner changes the password.

## 10. Quality criteria
- Every hit has a judgement and a reason.
- The number of files scanned and not scanned is in the report.
- No secret was printed, copied, tried or photographed.
