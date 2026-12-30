---
name: qa-performance-testing
description: Use when pages or actions are slow, before a release, or when performance testing is requested - measuring page load and Core Web Vitals, API response times, slow rendering and long tasks, repeated or unnecessary requests, oversized resources, and growing memory or CPU use by the application, under realistic single-user or light, authorised concurrent use. Not for uncontrolled load or stress testing.
---

# Skill: Performance Testing

> **Start with `qa-hero-orchestrator`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `evidence-rules §5`.

## 1. Purpose and scope
Measures how fast the application responds for real users, and finds the bottlenecks behind slowness.
- **In scope:** page load timings and Core Web Vitals; API response times; long tasks and slow rendering; duplicate, repeated and N+1 requests; payload and asset sizes, compression and caching; the application's own memory and CPU growth in the browser; comparing pages; light concurrency when authorised.
- **Not in scope (owner):** the testing machine's CPU budget → qa-cpu-resource-guard (it limits *our* load, while this skill measures the *app's*). API contract → qa-api-integration-testing. Load, stress, soak and DoS testing are out of scope unless the user authorises a dedicated, controlled load test with its own plan.

## 2. When to activate
- "It's slow", "the page takes forever", timeouts, before-release checks, after adding heavy features or libraries.
- Performance investigation (together with qa-failure-root-cause-analysis).

## 3. Required inputs
- Pages, flows and endpoints in scope; environment; test account.
- **Thresholds** from the project (SLAs, budgets). If there are none, use these defaults and say so:
  - LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 (Web Vitals "good");
  - TTFB ≤ 0.8 s;
  - API ≤ 1 s for reads and ≤ 2 s for writes;
  - single image ≤ 500 KB.
- Network profile to measure under (e.g. unthrottled plus one throttled profile), and authorisation for any concurrent sessions.
- Optional: server-side data (APM traces, server logs, database slow-query logs) when the user gives access; it separates server time from network and front-end time. Without it, say the server-side cause is a hypothesis.

## 4. Workflow
1. **Record the environment:** machine, browser and version, network (and throttling), build, data volume, time of day. Measurements are only comparable under the same conditions.
2. **Isolate the machine:** no other browser work, builds or agents during measurement (qa-cpu-resource-guard). Results taken while CPU is high are invalid.
3. **Page loads:** for each page, ≥ 3 cold runs (empty cache) and ≥ 3 warm runs. Report the median and the worst run.
   - Collect TTFB, DOMContentLoaded, load, LCP, CLS, request count, transferred KB, and long tasks.
   - Measure INP by performing the page's main interaction.
   - Use Lighthouse or the project's own performance tooling if installed; otherwise use the browser APIs (snippet below).
4. **API timings:** from the network capture of real UI flows (HAR or the browser tool's network log), list each endpoint's duration and size. Re-time slow ones directly (e.g. `curl -w '%{time_starttransfer} %{time_total}\n'`) to separate server time from browser and queueing time.
5. **Request hygiene:**
   - identical method + URL + body fired more than once within ~1 s by one action (duplicate fetch, effect loops);
   - one request per list item (N+1);
   - polling faster than needed;
   - requests whose responses are never used.
6. **Assets:** oversized images or bundles; text resources without gzip/brotli; missing cache headers on static files; render-blocking scripts and styles; unused large libraries.
7. **Rendering and app resources:**
   - long tasks (> 50 ms) during interactions and layout shifts;
   - JS heap growth across 5–10 repetitions of the same navigation (a leak signal; `performance.memory` exists in Chromium only);
   - the page's CPU staying busy while idle.
8. **Compare pages:** rank them by the main metric, find the slowest, and look for causes they share (the same endpoint, widget or script).
9. **Light concurrency** (only when authorised): a few parallel sessions on the critical flow, stopped immediately if error rates rise. Never on production without explicit authorisation.

Browser-API snippet: the body of an async function evaluated in the page after load (e.g. `page.evaluate(async () => { … })`, or a browser tool's evaluate). It works in any automation tool that can evaluate JavaScript:
```js
const nav = performance.getEntriesByType('navigation')[0];
const res = performance.getEntriesByType('resource');
const lcp = await new Promise(r => {
  new PerformanceObserver(l => r(l.getEntries().at(-1)?.startTime ?? null)).observe({ type: 'largest-contentful-paint', buffered: true });
  setTimeout(() => r(null), 3000);                       // no LCP entry (e.g. hidden tab) -> null, not a hang
});
const cls = await new Promise(r => {
  let v = 0; new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) v += e.value; })
    .observe({ type: 'layout-shift', buffered: true });
  setTimeout(() => r(+v.toFixed(3)), 500);
});
return ({ ttfbMs: Math.round(nav.responseStart), domContentLoadedMs: Math.round(nav.domContentLoadedEventEnd),
   loadMs: Math.round(nav.loadEventEnd), lcpMs: lcp && Math.round(lcp), cls, requests: res.length,
   transferKB: Math.round(res.reduce((s, x) => s + (x.transferSize || 0), 0) / 1024) });
```

## 5. Validation rules
- A slow result counts only after it is repeated (median of ≥ 3 runs) under recorded conditions.
- Separate the cause before reporting: server time vs network vs front-end vs third party vs our own machine. If unclear, use qa-failure-root-cause-analysis.
- Compare with a baseline or the previous build when one exists. A regression is a measurable change beyond normal run-to-run variation.

## 6. Dependencies
qa-cpu-resource-guard (measure on a quiet machine), qa-api-integration-testing (endpoint inventory), qa-failure-root-cause-analysis (bottleneck cause), qa-screenshot-annotation (evidence: waterfall or metrics rendered and annotated), qa-issue-management (duplicate check).

## 7. Output format
`artifacts/reports/performance-<YYYYMMDD>.md`:
```
| Page / flow / endpoint | Metric | Runs | Median | Worst | Threshold | Status | Likely bottleneck | Bug ID | Evidence |
```
Plus the environment record, the request-hygiene findings (duplicates, N+1, polling), the asset findings, and the slowest-pages ranking.
Issue types: `SlowPage`, `SlowApi`, `LongTask`, `LayoutShift`, `DuplicateRequest`, `NPlusOne`, `LargeAsset`, `NoCompression`, `NoCaching`, `MemoryGrowth`.

## 8. Limitations and safety
- Non-destructive and authorised only. No load or stress testing without a separate, approved plan.
- Measurements from a test environment do not equal production. State the environment with every number.
- Never send many requests to third-party services (payment, maps, email) while measuring.

## 9. Example
Orders list: median LCP 4.8 s over 3 cold runs (threshold 2.5 s).
- **Waterfall:** `GET /orders` takes 3.9 s server time (curl `time_starttransfer` 3.8 s), and the page also fires `GET /customers/{id}` 50 times, once per row.
- **Findings:** two issues, `SlowApi` and `NPlusOne`.
- **Evidence:** an annotated waterfall plus the HAR excerpt.
- **Next step:** the cause of the slow query is a hypothesis for qa-failure-root-cause-analysis.

## 10. Quality criteria
- Every number states its runs, median, conditions and threshold source.
- No measurement was taken while the machine was overloaded.
- Every slow result names its most likely bottleneck, or says it is unknown.
- No uncontrolled load was generated.
