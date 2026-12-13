# QA-agent-skills

Reusable **Software Quality Assurance skills** and **specialised QA agents** for [Claude Code](https://claude.com/claude-code). With them, an AI agent can test a web application page by page and action by action, and every bug comes with annotated screenshot evidence and an Excel record you can trace.

There is no framework and no application in this repo: only skills (`.claude/skills/*/SKILL.md`) and agents (`.claude/agents/*.md`), each of which can be invoked on its own.

## Skills (12)

| Skill | Purpose |
|---|---|
| `qa-page-action-coverage` | Discover every page/role and every interactive element, execute every action, and track **page** and **action** coverage separately |
| `qa-functional-testing` | CRUD; validation; search/filter/sort/pagination; positive, negative, boundary and edge cases; persistence |
| `qa-calculation-testing` | Independent expected-value check of subtotal, discount, VAT/tax, commission, grand total, rounding, dates and currency |
| `qa-react-admin-vendor-sync` | Admin → Vendor sync (live, after refresh, after re-login), stale state, races, duplicate requests, role permissions |
| `qa-rtl-language-testing` | Every language; RTL/LTR layout; mirrored icons; mixed RTL/LTR text; switching language without breaking anything |
| `qa-theme-testing` | Dark and light mode on every page: WCAG contrast, whether components follow the theme, persistence |
| `qa-responsive-testing` | 375×812, 390×844, 768×1024, 1366×768 and 1920×1080: overflow, navigation, tables, modals, touch |
| `qa-ui-ux-testing` | Consistency, overlap, broken images and icons, loading/empty/error states, keyboard use, focus indicators |
| `qa-api-integration-testing` | Status codes, schema, UI = API, authentication/authorisation, error handling, duplicate and slow calls |
| `qa-regression-testing` | Impact-based selection, fix verification, comparison with a baseline, side effects |
| `qa-screenshot-annotation` | **Required for every issue**: original plus annotated PNG (red box, arrow, description), combined PNG for multi-screen bugs, exact filename written to Excel |
| `qa-cpu-resource-guard` | Multi-agent runs: CPU check before each dispatch, agents started one at a time, total CPU kept **below 95%** (hold queue / reduce parallelism), resource log |

Every skill enforces the same rules:
- never report Pass without executing the test;
- never skip a test silently;
- every failure includes the actual result and evidence;
- existing Excel data is preserved;
- production data is never changed without authorisation.

## Agents (12)

| Agent | Role | Main skills |
|---|---|---|
| `qa-engineer` | Manual and exploratory execution, fix verification | functional, ui-ux, page-action-coverage, regression, screenshot |
| `qa-test-analyst` | Requirements, test case design, traceability, gaps | functional, calculation, page-action-coverage |
| `sdet-automation-engineer` | Playwright (JavaScript) automation, API checks, CI results | functional, api, regression, screenshot |
| `test-architect` | Strategy, standards, techniques, risk, quality gates | all (as a technique catalogue) |
| `qa-lead` | Assignment, progress, coverage review, release readiness | page-action-coverage, regression, screenshot, cpu-resource-guard |
| `qa-manager` | Quality objectives, metrics, stakeholder reporting | regression |
| `calculation-logic-agent` | Every calculation and business rule | calculation, api, screenshot |
| `react-integration-agent` | Admin ↔ Vendor sync, React state, UI = API, roles | react-admin-vendor-sync, api, screenshot |
| `rtl-localization-agent` | Languages, RTL/LTR, translations | rtl-language, page-action-coverage, screenshot |
| `responsive-theme-agent` | 5 viewports × light/dark themes | responsive, theme, ui-ux, screenshot |
| `bug-reporting-agent` | Evidence audit, bug register, deduplication, Excel references | screenshot, regression |
| `qa-checker` | **Independent auditor**: validates every skill and agent against seeded defects and trusts no report it has not verified | all |

Each agent declares its skills in its frontmatter and lists what it does **not** do, so responsibilities don't overlap.

## Evidence and Excel conventions

```
artifacts/screenshots/original/TC_001_Order_AmountMismatch_Desktop_20261208.png
artifacts/screenshots/annotated/TC_001_Order_AmountMismatch_Desktop_20261208.png
artifacts/screenshots/combined/TC_014_Vendor_StaleData_Combined_20261208.png   # only when needed
```
- Viewport tokens: `Mobile375`, `Mobile390`, `Tablet`, `Laptop`, `Desktop`.
- A **combined screenshot** (annotated panels side by side / in sequence, each captioned) is added when a bug spans several screens or states: multi-step flows, before/after, Admin vs Vendor, UI vs API, viewport/theme/language comparisons.
- Files are never overwritten; a repeat gets a `_02`, `_03` suffix.
- The Excel **Screenshot Reference** column holds the exact filename(s), separated by `; `.

Excel columns: Test Case ID, Module, Feature Name, Test Case Description, Test Data, Test Steps, Expected Result, Actual Result, Execution Status (Pass/Fail/Blocked/Not Executed), Priority, Bug ID, Screenshot Reference.

## Usage

Copy `.claude/` into your project (or `~/.claude/` to use it everywhere), then:

```bash
claude --agent qa-lead        # plan and dispatch a full QA cycle
claude --agent qa-checker     # validate the skills and agents (needs a target app)
```
Or ask in a session, e.g. *"Use the calculation-logic-agent to verify order totals on https://staging.example.com"*.

The agents expect a browser tool (Playwright or a browser MCP), and Python with `openpyxl` (or Node with `exceljs`) for the Excel updates.

## Validation status

See [`validation/validation-report-20261208.md`](validation/validation-report-20261208.md). The independent checker validated the configuration and the evidence and Excel code paths, and the defects it found have been fixed. Runs against a real application and live agent runs are still **pending**: they need a target URL and Admin/Vendor credentials. Until then the system is **NOT READY**.
