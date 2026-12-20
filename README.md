# QA-agent-skills

Reusable **Software Quality Assurance skills** and **specialised QA agents** for [Claude Code](https://claude.com/claude-code). With them, an AI agent can test a web application page by page and action by action, and every bug comes with annotated screenshot evidence and an Excel record you can trace.

There is no framework and no application in this repo: only skills (`.claude/skills/*/SKILL.md`) and agents (`.claude/agents/*.md`), each of which can be invoked on its own.

## Skills (16)

Start any SQA task with **`qa-hero-orchestrator`**: it inspects the available skills, picks the right ones, enforces the global rules, and verifies the outputs before reporting.

| Skill | Purpose |
|---|---|
| `qa-hero-orchestrator` | **Central controller**: skill inventory and routing, global SQA rules, CPU limit (hard ceiling 95%), conflict resolution, final verification and report |
| `qa-page-action-coverage` | Discover every page/role and every interactive element, execute every action, and track **page** and **action** coverage separately |
| `qa-functional-testing` | CRUD; validation; search/filter/sort/pagination; positive, negative, boundary and edge cases; persistence |
| `qa-calculation-testing` | Independent expected-value check of subtotal, discount, VAT/tax, commission, grand total, rounding, dates and currency |
| `qa-react-admin-vendor-sync` | Admin → Vendor sync (live, after refresh, after re-login), stale state, races, duplicate requests, role permissions |
| `qa-rtl-language-testing` | Every language; RTL/LTR layout; mirrored icons; mixed RTL/LTR text; switching language without breaking anything |
| `qa-theme-testing` | Dark and light mode on every page: WCAG contrast, whether components follow the theme, persistence |
| `qa-responsive-testing` | 375×812, 390×844, 768×1024, 1366×768 and 1920×1080: overflow, navigation, tables, modals, touch |
| `qa-ui-ux-testing` | Consistency, overlap, broken images and icons, loading/empty/error states, keyboard use, focus indicators |
| `qa-api-integration-testing` | Status codes, schema, UI = API, authentication/authorisation, error handling, duplicate and slow calls |
| `qa-regression-testing` | **Retesting** existing issues (Fixed / Still Reproducible / Partially Fixed / Cannot Verify), impact-based regression, baseline comparison, side effects |
| `qa-screenshot-annotation` | **Required for every issue**: actual plus annotated PNG (red box or circle, arrow, label), combined PNG for multi-screen bugs, exact filename written to Excel |
| `qa-evidence-naming` | Single source of truth for evidence filenames and the `SQA-Evidence/` folders |
| `qa-issue-management` | Issue-list workbook: right worksheet, duplicate detection, add new issues, update existing ones after retest |
| `qa-drive-evidence` | Upload annotated images to the given Google Drive folder, verify them, return normal URLs (never invented) |
| `qa-cpu-resource-guard` | **The one place for CPU rules**: CPU check before each agent or browser worker starts, one at a time, total CPU kept **below 95%** (aim below 85%), hold queue / reduce parallelism, resource log |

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
| `qa-lead` | Assignment, progress, coverage review, release readiness | hero-orchestrator, page-action-coverage, regression, screenshot, cpu-resource-guard |
| `qa-manager` | Quality objectives, metrics, stakeholder reporting | regression |
| `calculation-logic-agent` | Every calculation and business rule | calculation, api, screenshot |
| `react-integration-agent` | Admin ↔ Vendor sync, React state, UI = API, roles | react-admin-vendor-sync, api, screenshot |
| `rtl-localization-agent` | Languages, RTL/LTR, translations | rtl-language, page-action-coverage, screenshot |
| `responsive-theme-agent` | 5 viewports × light/dark themes | responsive, theme, ui-ux, screenshot |
| `bug-reporting-agent` | Evidence audit, bug register, deduplication, Excel references, Drive uploads | screenshot, evidence-naming, issue-management, drive-evidence, regression |
| `qa-checker` | **Independent auditor**: validates every skill and agent against seeded defects and trusts no report it has not verified | all |

Each agent declares its skills in its frontmatter and lists what it does **not** do, so responsibilities don't overlap.

## Evidence and Excel conventions

`[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png` (details in `qa-evidence-naming`):
```
SQA-Evidence/Issues/BUG-001/BUG-001_Admin_Login_Actual_01.png
SQA-Evidence/Issues/BUG-001/BUG-001_Admin_Login_Annotated_01.png
SQA-Evidence/Issues/BUG-002/BUG-002_Vendor_Order_Combined_01.png
SQA-Evidence/Retesting/BUG-001/BUG-001_Admin_Login_Retest_01.png
```
- EvidenceType: `Actual`, `Annotated`, `Combined`, `Retest`, `RetestAnnotated`. Originals are never edited; annotations are separate files.
- A **combined screenshot** (annotated panels side by side / in sequence, each captioned, with a title line) is added when a bug spans several screens or states: multi-step flows, before/after, Admin vs Vendor, UI vs API, viewport/theme/language comparisons.
- Viewport, language or theme go at the end of Feature (`CheckoutMobile375`, `InvoiceArabicDark`).
- Files are never overwritten; a repeat takes the next Sequence.
- The Excel reference column holds the exact filename(s), separated by `; `. The issue list also gets the verified Google Drive URL as a normal link, never a link chip.

Test-case Excel columns: Test Case ID, Module, Feature Name, Test Case Description, Test Data, Test Steps, Expected Result, Actual Result, Execution Status (Pass/Fail/Blocked/Not Executed), Priority, Bug ID, Screenshot Reference.

## Usage

Copy `.claude/` into your project (or `~/.claude/` to use it everywhere), then:

```bash
claude --agent qa-lead        # plan and dispatch a full QA cycle
claude --agent qa-checker     # validate the skills and agents (needs a target app)
```
Or ask in a session, e.g. *"Use the calculation-logic-agent to verify order totals on https://staging.example.com"*.

The agents expect a browser tool (Playwright or a browser MCP), and Python with `openpyxl` (or Node with `exceljs`) for the Excel updates. Drive uploads need a connected and authorised Google Drive (connector or a configured `rclone`); without it, uploads are reported as failed and no URL is written.

## Validation status

See [`validation/validation-report-20261208.md`](validation/validation-report-20261208.md). The independent checker validated the configuration and the evidence and Excel code paths, and the defects it found have been fixed. Runs against a real application and live agent runs are still **pending**: they need a target URL and Admin/Vendor credentials. Until then the system is **NOT READY**.
