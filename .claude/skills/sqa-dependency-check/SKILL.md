---
name: sqa-dependency-check
description: Use when the third-party packages, plugins, images or build steps of a project have to be checked for known vulnerabilities, outdated or abandoned components, missing lock files, unpinned versions or risky install scripts - from the project's own manifests and lock files, without attacking anything.
---

# Skill: Dependency & Supply Chain Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.

## 1. Purpose and scope
Shows which third-party parts are risky, and whether that risk is real in this project.
- **In scope:** manifests and lock files, known advisories, outdated and unmaintained components, scripts and libraries loaded from a CDN, container base images, plugins, install scripts, and the integrity of build and update steps. OWASP A03:2025, A08:2025.
- **Not in scope (owner):** secrets in the same files → sqa-secret-scan. Wrong settings of a component → sqa-security-config-test. Updating a package → the developers.

## 2. When to activate
- Security assessments and release checks, when the project's files are available.
- A dependency upgrade, a new plugin, a new base image, or news about a weakness in a component.

## 3. Required inputs
- Read access to the project, with its manifests and lock files (`package-lock.json`, `composer.lock`, `pubspec.lock`, `requirements.txt`, `go.sum`, `Gemfile.lock`, `Dockerfile` and the like).
- Which components reach production, and which are only for development.

**Preconditions:**
- **Approval for online lookups.** Audit commands send the list of packages to an outside service. Ask the user once, and record the answer. Without it, use only an offline database, or report the lookup as Blocked.
- The audit tool of the ecosystem is present. Nothing is installed without approval.

## 4. Workflow
1. **Inventory.** Per ecosystem: manifest, lock file, number of direct and indirect packages. Report a missing lock file.
2. **Run the ecosystem's own audit in read-only form,** such as `npm audit --json`, `composer audit --format=json` or `pip-audit`. Never the fixing form (`npm audit fix`): it changes the project. Save the raw output with the tool's version and the date.
3. **Confirm the version** in the lock file. The manifest's range is not what is installed.
4. **Is it reachable?** For each High or Critical advisory: is the component shipped, is the affected function used, and can outside input reach it? Read the code; do not try the weakness.
5. **Maintenance.** Note components without releases for years, archived ones, and versions without support.
6. **Integrity.** Lock file in Git and used by the build (`npm ci`, not `npm install`), fixed versions, hashes on CDN scripts, signed or pinned images and build actions, packages from the expected registry.
7. **Scripts.** List install scripts of packages, and names that look like a well-known package but are not.
8. **Recommend** the smallest safe version, and say whether it is a major change.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Lock file present, no advisory | Recorded with tool, version, date and package count |
| Negative | An advisory for a shipped and reachable component | Reported with the path to it and the fixed version |
| Negative | An advisory for a development tool only | Reported separately, lower |
| Negative | The audit cannot reach its database | Blocked. Never "no vulnerabilities" |
| Boundary / edge | Two versions of one package installed | Each judged alone |
| Boundary / edge | Advisory without a fixed version | Mitigation or replacement is recommended |
| Boundary / edge | A private package with the name of a public one | The registry is checked and reported |

## 5. Validation rules
- An advisory is a fact about the component, not about this application.
- Zero results count only when the tool ran, read the right lock file, and had its database.
- State the age of the data. Tomorrow's result can differ.

**Failure classification:** a matching advisory is a **Potential Vulnerability** until its use in this application is shown. Shown to be unreachable: **Security Observation**. Old without an advisory: **Security Observation**. No access or no approval: **Blocked**. This skill never exploits a component, so it confirms only what can be shown safely.

## 6. Dependencies
sqa-risk-score (the advisory's score is a start, not the result), sqa-secret-scan, sqa-regression-test (after an upgrade), sqa-test-strategy.

## 7. Output format
`artifacts/reports/dependency-security-<YYYYMMDD>.md`:
```
Tool … version … · database date … · lock files read: … · packages: direct … / indirect …
| Package | Installed | Advisory | Severity there | Shipped? | Reachable? (evidence) | Fixed in | Major change? | Class |
```
**Evidence:** the raw audit output, unchanged, and the lines of the lock file and the code.
**Reporting:** first what is shipped and reachable. Development tools get their own list.

## 8. Limitations and safety
- Reading the project's own files needs no host scope. Sending a package list to an online advisory service needs the user's approval first (`sqa-security-scope §1`).
- The project is not changed: no install, no update, no fix.
- Known weaknesses only. Code copied into the project by hand is invisible to these tools.
- Deciding whether code is reachable from reading alone can be wrong. Say how sure you are.

## 9. Example
`composer audit` names an advisory (High) for an image library.
- **Lock file:** the affected version is installed and shipped.
- **Use:** the avatar upload calls the affected function with a user's file.
- **Class:** Potential Vulnerability, provisional High. Fixed in the next minor version. Recommended before release, with regression of uploads.

## 10. Quality criteria
- Every ecosystem in the project appears, or is listed as not checked.
- Each High or Critical advisory has a reachability statement with evidence.
- Nothing in the project changed.
