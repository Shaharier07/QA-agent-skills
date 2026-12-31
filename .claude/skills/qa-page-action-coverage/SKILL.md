---
name: qa-page-action-coverage
description: Use when asked for complete or full application testing, to test "every page" or "every button", to map an app, or to prove nothing was skipped - discovers every page, module and interactive element per role, executes every available action, verifies navigation and redirects, and tracks page and action coverage separately.
---

# Skill: Complete Page & Action Testing

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `evidence-rules §5`.

## 1. Skill Name
`qa-page-action-coverage` — Complete Page & Action Testing

## 2. Description
Systematically discovers all reachable pages/routes and every interactive element (buttons, links, forms, dropdowns, tabs, modals, menus, toggles, accordions, pagination, icon buttons) for every user role, executes each action once in a safe way, and records what happened. Produces two independent coverage ledgers: **Page Coverage** and **Action Coverage**.

## 3. Objective
Guarantee that no available page or action is skipped silently; detect broken routes, dead links, unresponsive controls, JS errors and inaccessible pages; give every other skill a complete inventory to work from.

## 4. Instructions
**Common rules (apply to every execution of this skill):**
- Never report **Pass** without actually executing the check in this run; statuses are never copied from earlier runs or assumed.
- Never skip a test silently: anything not executed is **Not Executed** or **Blocked** with a written reason.
- Every **Fail** states the actual result (observed values) next to the expected result.
- Every confirmed issue goes through the *Issue Evidence Workflow* (evidence-rules §1) **automatically**: duplicate check in **qa-issue-management** (a duplicate gets no new screenshots), then original + annotated (+ combined when one image is not enough) screenshots via **qa-screenshot-annotation**, named per **qa-evidence-naming**, uploaded and linked via **qa-drive-evidence**. If those skills are unavailable, save the untouched screenshot as `SQA-Evidence/Issues/<IssueID>/<IssueID>_<Module>_<Feature>_Actual_NN.png` and an annotated copy (red rectangle, arrow, short description, page/component) beside it as `..._Annotated_NN.png` (next free `NN`, never overwrite). The Reference cell gets only direct links (the verified Drive URL, else the annotated file's `file:///` link), never filenames or text. Global rules and skill routing: **qa-hero-orchestrator**.
- Excel: preserve all existing information; update only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) of the rows you executed.
- Do not create, modify or delete production data without explicit written authorisation; without it, write-dependent cases are **Blocked** (reason: no write authorisation).
- Allowed statuses: Pass / Fail / Blocked / Not Executed.

- Use a real browser through whatever tooling the environment has (see qa-hero-orchestrator *Environment and tool discovery*); Playwright snippets in these skills are examples, not requirements. Journeys and heuristics beyond this element inventory → qa-autonomous-exploratory-testing; coverage measurement across requirements, roles and browsers → qa-test-coverage-analysis (it reads the ledgers produced here).
- Discover pages from **all** sources: navigation menus, sidebars, footers, in-page links, buttons that navigate, breadcrumbs, sitemap/robots, router config or route files (if the code is readable), and URLs observed in network traffic. Repeat discovery per role the project has (e.g. anonymous, admin, vendor, customer), and for any other role supplied.
- Record a page even if it fails to load (status ≥ 400, blank, error boundary, redirect loop).
- For each page, enumerate interactive elements with a DOM query such as: `a[href], button, [role=button], input, select, textarea, [role=tab], [role=menuitem], [aria-haspopup], [aria-expanded], [contenteditable], summary, [onclick], [tabindex]:not([tabindex="-1"])`. Include elements inside modals, drawers, tabs and collapsed sections: open them, then enumerate again.
- **Execute** every action. For destructive actions (Delete, Cancel order, Payout, Send email, etc.), run them only on test data that you created yourself. On production, when the environment is not explicitly authorised for writes, or when a deletion is not authorised (`test-data-retention §7`), open the confirm dialog, verify it, then cancel, and record the action as `Executed (confirm-only)` with the reason.
- After each action, verify the result: navigation target, modal opened, toast/message, state change, network call status, and console errors.
- Never mark an action `Executed` unless it was actually triggered. Anything not executed is `Skipped` with a written reason (e.g. "requires payment gateway", "production – no write authorisation").
- A page that loads is not a pass. Where an action submits, calculates or saves, verify the outcome: data persisted after refresh, frontend matches backend, totals correct, validation messages right, with positive, negative and boundary inputs. Hand deeper checks to **qa-functional-testing** and **qa-calculation-testing**, and record that hand-off in the ledger.
- Before recording any defect, run the duplicate check in **qa-issue-management**: a known issue is updated, not re-reported.
- Every defect needs evidence: invoke **qa-screenshot-annotation** (names per **qa-evidence-naming**, upload via **qa-drive-evidence**).
- **CPU**: follow **qa-cpu-resource-guard** for the whole crawl (95% hard ceiling, aim below 85%; browsers and workers started one at a time). Never skip checks to save CPU; record throttles in the summary.
- When updating Excel, preserve all existing content. Write only Actual Result, Execution Status, Bug ID and Screenshot Reference (direct links only, qa-drive-evidence) for the rows you executed.

## 5. Execution Steps
1. Read inputs (base URL, roles/credentials, environment, Excel path). Confirm whether writes are authorised.
2. For each role: log in → crawl breadth-first from the start pages (same origin only) → record URL, final URL, HTTP status, title, load errors, console errors.
3. Merge routes from code/router/sitemap if available. Visit routes found only there and flag them as `Unlinked route` if no UI path reaches them.
4. For each page: enumerate interactive elements → assign each a stable Action ID (`<PageKey>-A###`) → execute → verify → record the outcome.
5. Open every modal/drawer/tab/dropdown and enumerate its inner actions (nested IDs `<PageKey>-A###.##`).
6. Compare role views: pages and actions visible to one role but not another must match the permission rules. Hand the differences to **qa-auth-role-permission**, which owns the permission verdict (including direct URL/API access).
7. Capture evidence for each defect (broken route, dead button, JS error, unexpected redirect, 4xx/5xx).
8. Write both coverage ledgers and update Excel rows.

## 6. Testing Checklist
- [ ] Every role crawled separately
- [ ] Menus, sidebars, footers, breadcrumbs, in-page links collected
- [ ] Route config / sitemap cross-checked (if available)
- [ ] Every page: HTTP status, render, console errors recorded
- [ ] Buttons, links, forms, dropdowns, tabs, modals, menus, toggles, pagination enumerated
- [ ] Hidden/nested elements (modals, collapsed panels, tabs) opened and enumerated
- [ ] Every action executed or marked Skipped with a reason
- [ ] Destructive actions only on self-created test data or confirm-only
- [ ] Broken routes / 404 / 500 / redirect loops flagged with evidence
- [ ] Submissions/calculations/saves verified (persistence, UI = backend, validation), not just "page loaded"
- [ ] Every defect duplicate-checked against the issue list before reporting
- [ ] CPU kept under the limit per qa-cpu-resource-guard (throttles recorded)
- [ ] Page and action coverage percentages computed separately

## 7. Expected Results
- All discovered pages load (2xx, or an intended 3xx) for authorised roles; unauthorised roles are redirected or denied.
- Every action produces its intended effect without console errors or failed requests.
- Page coverage = 100% of discovered pages visited. Action coverage = 100% of enumerated actions executed or skipped with a justification.

## 8. Pass/Fail Criteria
- **Pass**: page loads and renders, all of its actions behave as intended, and there are no uncaught JS errors or failed requests.
- **Fail**: broken route, dead/no-op control, wrong navigation target, JS error, 4xx/5xx on a user action, or a role sees a page/action it must not (actual result + evidence required).
- **Blocked**: a page/action can't be reached because of an environment, data or permission dependency (reason required).
- **Not Executed**: skipped intentionally (reason required). A run with unexplained gaps in the ledger is invalid.

## 9. Required Inputs and Outputs
**Inputs**: base URL; role list with credentials; environment (local/staging/production) + write authorisation; start pages (optional); route file/sitemap (optional); Excel test case file path (optional).

**Outputs** (under `artifacts/`):
- `reports/page-coverage-<YYYYMMDD>.md` — | Role | Page/Route | Source | HTTP | Final URL | Console errors | Actions found | Actions executed | Status |
- `reports/action-coverage-<YYYYMMDD>.md` — | Action ID | Role | Page | Element (label/selector) | Type | Executed? | Result | Status | Reason if skipped | Bug ID | Screenshot |
- Summary: pages discovered/visited, actions found/executed/passed/failed/blocked/skipped, coverage % for each, defects with Bug IDs, duplicates skipped, untested areas with reasons, CPU throttles
- Evidence files and Excel updates per **qa-screenshot-annotation**
