---
name: sqa-mobile-security-test
description: Use when an Android or iOS app needs a security check - what it stores on the device, tokens in logs or backups, network protection, permissions, deep links and exported screens, WebViews, screenshots in the app switcher, secrets in the package, or access after logout - with a test build on a test device or emulator.
---

# Skill: Mobile App Security

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Authorisation first (mandatory):** before the first request to a host, run the scope gate `security_scope.py check --url <URL> --category mobile` (sqa-threat-model). Without exit code 0 the check is Blocked (`sqa-security-scope §1`). Use harmless probes, your own accounts and the smallest proof (`sqa-security-scope §2`).
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows what a lost phone, another app or a curious user could get from the app.
- **In scope, by the OWASP MASVS groups:** storage, cryptography, authentication, network, platform (links, permissions, WebViews), code, resilience, privacy.
- **Not in scope (owner):** the API behind the app → sqa-api-security-test. Sign-in rules → sqa-login-security-test. Layout and function on devices → sqa-responsive-test, sqa-functional-test.

## 2. When to activate
- The product has a mobile app, native or cross-platform such as Flutter or React Native.
- A change in sign-in, storage, links, push messages, payments or a new SDK.

## 3. Required inputs
- A test build (APK or IPA) from the project, a test device or emulator, test accounts.
- The list of permissions with their reason, and of deep links with their target.
- Read access to the source, when allowed.

**Preconditions:**
- The app is a test build against an environment in scope.
- The device holds no private data of a person.
- Without a device or emulator, only the source and package checks run. The rest is Blocked.

## 4. Workflow
1. **Package.** Read the manifest or `Info.plist`: permissions, exported components, links, backup setting, clear-text traffic, debug flag. Search the strings of the package for server keys with sqa-secret-scan.
2. **Storage.** Sign in, use the main screens, and look at the app's own storage on the test device: preferences, databases, files, cache. Tokens belong in Keystore or Keychain.
3. **Logs.** Follow the device log during sign-in, payment and an error. No token, password or personal data.
4. **Network.** All calls use HTTPS. When the team provides a test certificate for its own environment, check that an unknown certificate is refused. Protection is not removed or bypassed.
5. **Links and components.** Open each deep link signed out, signed in, and as another role, with a foreign ID. Exported screens ask for sign-in too.
6. **WebViews.** Only the intended hosts load. Links to other hosts open outside the app.
7. **Session.** After logout: storage, notifications, widgets and the back button. After a password change: the app's old session.
8. **Display.** Sensitive screens in the app switcher, copied values in the clipboard, notifications on the lock screen.
9. **Permissions.** Each is asked when needed, and the app works sensibly when refused.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Sign in, close and open the app | Session as documented |
| Positive | A deep link to an own record, signed in | The right screen |
| Negative | The same link signed out or with a foreign ID | Sign-in, or access refused |
| Negative | Search for the test token in files and logs | Not found in plain form |
| Negative | Back button after logout | No private screen |
| Boundary / edge | Permission refused for good | Clear message, no crash |
| Boundary / edge | App restored from a backup on another test device | New sign-in needed |
| Boundary / edge | Oldest supported version of the system | The same protection, or a documented limit |

## 5. Validation rules
- Something readable only with full control of the device is rated lower than something any app can read.
- A missing protection against analysis (root detection, obfuscation) is no vulnerability by itself.
- Debug builds log more than release builds. Say which one was tested.

**Failure classification:** a token in the log or in open storage, or a screen that opens without sign-in: **Confirmed Vulnerability**. Exported component without a shown effect: **Potential Vulnerability**. Missing hardening: **Security Observation**.

## 6. Dependencies
sqa-threat-model (scope gate), sqa-secret-scan (package strings), sqa-session-security-test, sqa-api-security-test, sqa-risk-score, sqa-test-data-registry.

## 7. Output format
`artifacts/reports/mobile-security-<YYYYMMDD>.md`:
```
Build … (debug / release) · device … · system …
| MASVS group | Check | Platform | Expected | Actual | Class | Bug ID | Evidence |
```
**Evidence:** file path in the app's storage and the name of the entry, the log line with the token named by variable, and device screenshots.
**Reporting:** Android and iOS separately, because they often differ. Groups without a result are listed.

## 8. Limitations and safety
- Only apps of this project. No third-party apps, no store versions of others.
- No bypass of protection, no changed app, no reverse engineering beyond reading the package that the project supplied.
- iOS storage is readable only on a simulator or with a development build.

## 9. Example
After sign-in on an emulator, the file `shared_prefs/session.xml` holds the refresh token in plain text, and the manifest allows backup.
- **Expected:** token in the Keystore, no backup of this file.
- **Class:** Confirmed Vulnerability, MASVS storage. The value is named `$QA_TEST_USER_002_REFRESH_TOKEN` in the report.

## 10. Quality criteria
- Every MASVS group has a result, or the reason why it was not checked.
- Build type, device and system are in the report.
- No protection was removed to obtain a result.
