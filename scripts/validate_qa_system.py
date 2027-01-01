#!/usr/bin/env python3
"""Static validator for the SQA agent, skill and rules system in `.claude/`.

Usage (from the repository root):
    python3 scripts/validate_qa_system.py                  # check everything
    python3 scripts/validate_qa_system.py --write-mapping  # regenerate docs/AGENT-SKILL-MAPPING.md, then check

Optional: QA_BANNED_TERMS="name1,name2" lists project or company names that must never
appear in an agent file (project independence).

It checks structure and cross-references only. It never runs a test against an
application, so a clean result says nothing about the quality of any product.
"""
import os
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
ROOT = REPO / ".claude"
SK, AG, RU, DOCS = ROOT / "skills", ROOT / "agents", ROOT / "rules", REPO / "docs"
MAPPING = DOCS / "AGENT-SKILL-MAPPING.md"
P = []  # problems

PHASES = {
    "orchestration": "Orchestration",
    "01-strategy": "Phase 01, Project understanding & QA strategy",
    "02-test-planning": "Phase 02, Test planning & design",
    "03-readiness": "Phase 03, Environment & test readiness",
    "04-functional-execution": "Phase 04, Functional execution",
    "05-specialist-testing": "Phase 05, Specialist testing",
    "06-evidence-validation": "Phase 06, Evidence & quality validation",
    "07-defect-triage": "Phase 07, Defect triage & RCA",
    "08-regression-retesting": "Phase 08, Regression & retesting",
    "09-release-readiness": "Phase 09, Final QA audit & release readiness",
}
SECT = ["Agent Identity", "Scope of Responsibility", "Activation Conditions", "Input Requirements", "Execution Workflow",
        "Testing and Analysis Rules", "Tool and Skill Selection", "Evidence and Validation", "Output Format", "Handoff Protocol"]
RESTRICTED_OK = {"sqa-manager", "sqa-lead", "sqa-architect", "sqa-test-planner", "sqa-coverage-checker",
                 "sqa-report-writer", "sqa-automation-reviewer"}
DISCOVERING = """sqa-tester sqa-automation-engineer sqa-exploratory-tester sqa-api-tester sqa-calculation-tester
sqa-integration-tester sqa-security-lead sqa-accessibility-tester sqa-visual-tester sqa-browser-tester
sqa-performance-tester sqa-edge-case-tester sqa-responsive-tester sqa-language-tester sqa-database-tester
sqa-retester sqa-background-tester sqa-web-security sqa-api-security sqa-business-security sqa-mobile-security
sqa-vulnerability-checker sqa-reliability-tester""".split()
EVIDENCE_SKILLS = ["sqa-screenshot", "sqa-evidence-naming", "sqa-drive-upload", "sqa-issue-tracking"]
APPROVAL = ("Ask sqa-lead before", "Ask the user before", "Escalate to sqa-manager", "Ask sqa-manager before")
DOC_FILES = ["QA-AGENT-ARCHITECTURE.md", "QA-EXECUTION-WORKFLOW.md", "AGENT-SKILL-MAPPING.md", "QA-QUALITY-GATES.md",
             "QA-ORCHESTRATION-GUIDE.md"]
RULE_FILES = ("sqa-core-rules", "sqa-agent-coordination", "sqa-evidence-integrity", "sqa-quality-gates", "sqa-testing-modes",
              "sqa-test-data-preservation", "sqa-security-scope")  # a new rules file: add it here
RULE_REF = r"(?<![\w-])(" + "|".join(RULE_FILES) + r")(?:\.md)?`? §(\d+)"
NAME = r"sqa(?:-[a-z0-9]+)+"                                    # the naming standard: lower-case kebab-case
NAME_MAP = SK / "sqa-hero/references/name-map.md"               # old name -> new name; the only file here that may hold old names
# words with the prefix that are no agent, skill or rule: report file names
NOT_A_NAME = {"sqa-checker-verification", "sqa-lead-review", "sqa-final-report", "sqa-project-plan", "sqa-tasks"}
AUTO_AGENTS = ("sqa-automation-engineer", "sqa-automation-reviewer")


def fm(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    meta, key = {}, None
    for line in m.group(1).splitlines():
        if re.match(r"^\s+- ", line) and key:
            meta.setdefault(key, []).append(line.split("- ", 1)[1].strip())
        elif ":" in line:
            key, val = line.split(":", 1)
            key, val = key.strip(), val.strip()
            meta[key] = val if val else []
    return meta, text[m.end():]


def section(body, title):
    return body.split(f"## {SECT.index(title) + 1}. {title}", 1)[-1].split("\n## ", 1)[0]


def read(p):
    return p.read_text(encoding="utf-8")


skills = {d.name: read(d / "SKILL.md") for d in sorted(SK.iterdir()) if (d / "SKILL.md").exists()}
nested = [p for p in SK.glob("*/*/SKILL.md")]
for p in nested:
    P.append(f"skill {p.relative_to(ROOT)}: nested skill folders are not discovered by Claude Code")
agent_files = {f.stem: f for f in sorted(AG.rglob("*.md"))}
agents = {n: read(f) for n, f in agent_files.items()}
home = {n: f.parent.name if f.parent != AG else "" for n, f in agent_files.items()}
RULES = {f.stem: read(f) for f in sorted(RU.rglob("*.md"))}
CLAUDE_MD = read(ROOT / "CLAUDE.md") if (ROOT / "CLAUDE.md").exists() else ""
README = read(REPO / "README.md")
hero = skills.get("sqa-hero", "")
known = set(skills) | set(agents) | set(RULES)


# ---------------------------------------------------------------- mapping document (generated)
def hero_inventory():
    inv = hero.split("## 5. Skill inventory", 1)[1].split("## 6.", 1)[0]
    rows, cat = {}, ""
    for l in inv.splitlines():
        m = re.match(r"\| (.*?) \| `([\w-]+)` \| (.*?) \| (.*?) \|$", l)
        if m:
            if m.group(1).strip("* "):
                cat = m.group(1).strip("* ")
            rows[m.group(2)] = (cat, m.group(3), m.group(4))
    return rows


def agent_names(text):
    found = re.findall(r"(?<![\w-])([a-z]+(?:-[a-z]+)+)(?![\w-])", text)
    out = []
    for f in found:
        if f in agents and f not in out:
            out.append(f)
    return out


def clip(s, n=110):
    s = re.sub(r"\s+", " ", s.replace("**", "")).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def ownership():
    coord = agents.get("sqa-coordinator", "")
    om = coord.split("### Ownership matrix", 1)[1].split("### Capability index", 1)[0] if "### Ownership matrix" in coord else ""
    return {m.group(1): m.group(2) for m in re.finditer(r"^\|[^|]*\| ([a-z-]+) \| (.*?) \|", om, re.M)}


def generate_mapping():
    own, inv = ownership(), hero_inventory()
    used = {}
    for n, t in agents.items():
        for s in fm(t)[0].get("skills", []):
            used.setdefault(s, []).append(n)
    L = ["# Agent-to-skill mapping", "",
         "> **Generated** by `python3 scripts/validate_qa_system.py --write-mapping` from the agent files, the coordinator's "
         "ownership matrix and the hero skill inventory. Do not edit by hand: change the source file and regenerate. "
         "The validator reports this file as stale when it no longer matches.", "",
         "Agents are the responsible workers; skills are reusable capabilities that several agents share. "
         "Every agent preloads `sqa-hero` first. Activation is task-driven: only the coordinator starts agents "
         "(`sqa-agent-coordination §1`). The default mode is Testing Mode: " + " and ".join(AUTO_AGENTS)
         + " work only in an automation mode the user explicitly asked for (`sqa-testing-modes §1`).", "",
         "## 1. Agents → skills (overview)", "",
         "*Evidence set* = " + ", ".join(EVIDENCE_SKILLS) + " (preloaded by every agent that finds issues, `sqa-evidence-integrity §1`).", "",
         "| Phase | Agent | Primary responsibility | Skills (preloaded) |", "|---|---|---|---|"]
    order = list(PHASES)
    names = sorted(agents, key=lambda n: (order.index(home[n]) if home[n] in order else 99, n))
    for n in names:
        sk = [s for s in fm(agents[n])[0].get("skills", []) if s != "sqa-hero"]
        if all(e in sk for e in EVIDENCE_SKILLS):
            sk = [s for s in sk if s not in EVIDENCE_SKILLS] + ["evidence set"]
        L.append(f"| {home[n]} | `{n}` | {clip(own.get(n, ''), 140)} | {', '.join(sk)} |")
    L += ["", "## 2. Agents in detail", "",
          "Upstream and downstream name the agents an agent receives from and hands over to; all dispatch still goes through "
          "the coordinator. Priority is the phase order; within a phase, the dependencies in *Parallel*.", ""]
    for n in names:
        meta, body = fm(agents[n])
        f = agent_files[n].relative_to(REPO).as_posix()
        act, ho = section(body, "Activation Conditions"), section(body, "Handoff Protocol")
        par = re.search(r"\*\*Parallel:\*\* (.*)", act)
        appr = next((m for m in (re.search(rf"\*\*{re.escape(a)}\*\*[^:]*: (.*)", ho) for a in APPROVAL) if m), None)
        appr_label = next((a for a in APPROVAL if f"**{a}**" in ho), "")
        inputs = [clip(l[2:]) for l in section(body, "Input Requirements").splitlines() if l.startswith("- ")]
        outs = re.findall(r"`((?:artifacts|SQA-Evidence)[^`]*)`", section(body, "Output Format"))
        recv = ho.split("**Receives from:**", 1)[1].split("- **Sends to", 1)[0] if "**Receives from:**" in ho else ""
        send = ho.split("**Sends to:**", 1)[1].split("- **Transfers", 1)[0] if "**Sends to:**" in ho else ""
        up = (["the user"] if re.search(r"\bthe user\b", recv) else []) + [a for a in agent_names(recv) if a != n]
        down = [a for a in agent_names(send) if a != n] + (["the user"] if re.search(r"\bthe user\b", send) else [])
        L += [f"### `{n}`", f"- **File:** [{f}](../{f}) · **Phase:** {PHASES.get(home[n], home[n])}",
              f"- **Primary responsibility:** {own.get(n, '')}",
              f"- **Skills:** {', '.join(meta.get('skills', []))}",
              f"- **Required input:** " + ("; ".join(inputs) if inputs else "see §4 of the agent file"),
              f"- **Expected output:** the 12-part standard output (`sqa-agent-coordination §7`)"
              + (f"; files: {', '.join('`' + o + '`' for o in dict.fromkeys(outs))}" if outs else ""),
              f"- **Upstream:** {', '.join(up) if up else 'the user'} · **Downstream:** {', '.join(down) if down else 'the user'}",
              f"- **Parallel:** {par.group(1) if par else '—'}",
              f"- **{appr_label or 'Approval'}:** {appr.group(1) if appr else '—'}", ""]
    L += ["## 3. Skills", "",
          "Skill folders stay flat (`.claude/skills/<skill>/SKILL.md`), the only layout Claude Code discovers. "
          "Categories follow the STLC and come from `sqa-hero` §5.", "",
          "| Category | Skill | Purpose | When to invoke | Used by (agents) | Works with (skills it names) | Runs |", "|---|---|---|---|---|---|---|"]
    for s in sorted(skills, key=lambda k: (inv.get(k, ("99",))[0], k)):
        cat, purpose, runs = inv.get(s, ("?", "?", "?"))
        d = fm(skills[s])[0].get("description", "")
        when = clip(d.split(" - ")[0].removeprefix("Use ").rstrip("."), 120)
        deps = sorted({r for r in re.findall(r"(?<![\w-])sqa-[a-z0-9]+(?:-[a-z0-9]+)*", skills[s]) if r in skills and r not in (s, "sqa-hero")})
        if s == "sqa-hero":
            deps = ["all skills (it routes to them)"]
        u = used.get(s, [])
        u_txt = "all agents" if len(u) == len(agents) else ", ".join(sorted(u))
        L.append(f"| {cat} | `{s}` | {clip(purpose, 120)} | {when} | {u_txt} | {', '.join(deps) or '—'} | {runs} |")
    L += ["", "Inputs and outputs of each skill: its *Required inputs* and *Output format* sections (or *Required Inputs and "
          "Outputs*, *Output*), in `.claude/skills/<skill>/SKILL.md`.", ""]
    return "\n".join(L)


if "--write-mapping" in sys.argv:
    DOCS.mkdir(exist_ok=True)
    MAPPING.write_text(generate_mapping(), encoding="utf-8")
    print(f"wrote {MAPPING.relative_to(REPO)}")

print(f"skills: {len(skills)}  agents: {len(agents)}  rules: {len(RULES)}")

# ---------------------------------------------------------------- skills
NEW10 = ["Purpose and scope", "When to activate", "Required inputs", "Workflow", "Validation rules", "Dependencies",
         "Output format", "Limitations and safety", "Example", "Quality criteria"]
for name, t in skills.items():
    meta, body = fm(t)
    if meta.get("name") != name:
        P.append(f"skill {name}: name does not match its folder")
    d = meta.get("description", "")
    if len(d) > 1024:
        P.append(f"skill {name}: description {len(d)} chars")
    if not re.match(r"Use (when|FIRST|whenever)", d):
        P.append(f"skill {name}: description does not start with 'Use when'")
    if name != "sqa-hero" and "**Start with `sqa-hero`.**" not in body:
        P.append(f"skill {name}: no pointer to the hero skill")
    heads = re.findall(r"^## \d+\. (.+)$", body, re.M)
    if "Purpose and scope" in heads and heads != NEW10:
        P.append(f"skill {name}: 10-section layout out of order")

# ---------------------------------------------------------------- references in every file
alltexts = (list(skills.items()) + list(agents.items()) + [("rules/" + k, v) for k, v in RULES.items()]
            + [("CLAUDE.md", CLAUDE_MD), ("README", README)]
            + [("docs/" + f.name, read(f)) for f in sorted(DOCS.glob("*.md"))])
secs = {f: set(re.findall(r"^## (\d+)\.", txt, re.M)) for f, txt in RULES.items()}
for name, t in alltexts:
    for ref in set(re.findall(r"(?<![\w/-])sqa-[a-z0-9]+(?:-[a-z0-9]+)*", t)):
        if ref not in known | NOT_A_NAME and name != "docs/QA-REORGANIZATION-REPORT.md":
            P.append(f"{name}: unknown reference {ref}")
    for f, n in re.findall(RULE_REF, t):
        if n not in secs.get(f, set()):
            P.append(f"{name}: reference {f} §{n} does not exist")
    for path in re.findall(r"\.claude/agents/[\w/-]+\.md", t):
        if not (REPO / path).exists():
            P.append(f"{name}: path {path} does not exist")
    if "<!-- FILL -->" in t:
        P.append(f"{name}: unfilled placeholder")
    if re.search(r"hero §(7\.\d|15 rule|13 (criteria|defaults))|\(§7\.\d", t):
        P.append(f"{name}: stale hero rule reference")
    for b in (r"filename\(s\)? (in|into) (the )?(excel|workbook)", r"exact filenames? in (the )?(excel|workbook)",
              r"reference column holds the exact filename", r"Excel cell = exact names", r"separated by `; `",
              r"leave the URL cell empty", r"evidence chain"):
        if re.search(b, t, re.I):
            P.append(f"{name}: old Reference-column wording /{b}/")

# ---------------------------------------------------------------- agents
banned = ["GO-WITH-RISKS", "ACCEPT-WITH-RISKS", "FIX_VERIFIED", "5 standard viewports", "Playwright + JavaScript when",
          "@gmail", "http://", "https://"] + [b.strip() for b in os.environ.get("QA_BANNED_TERMS", "").split(",") if b.strip()]
for name, t in agents.items():
    meta, body = fm(t)
    if meta.get("name") != name:
        P.append(f"agent {name}: name does not match its file")
        continue
    if home[name] not in PHASES:
        P.append(f"agent {name}: not in a phase folder ({home[name] or 'agents/'})")
    d = meta.get("description", "")
    if not d or len(d) > 1024:
        P.append(f"agent {name}: description length {len(d)}")
    sk = meta.get("skills", [])
    if not sk or sk[0] != "sqa-hero":
        P.append(f"agent {name}: sqa-hero is not the first skill")
    for s in sk:
        if s not in skills:
            P.append(f"agent {name}: skill {s} does not exist")
    if len(sk) != len(set(sk)):
        P.append(f"agent {name}: duplicate skills")
    if "tools" in meta and name not in RESTRICTED_OK:
        P.append(f"agent {name}: tools restricted but the role needs browser or MCP tools")
    team = re.search(r"> \*\*Team:\*\* (.*)", body)
    if not team:
        P.append(f"agent {name}: no Team line")
    elif home[name] in PHASES and not team.group(1).startswith(PHASES[home[name]]):
        P.append(f"agent {name}: Team line does not name its phase '{PHASES[home[name]]}'")
    heads = [h for h in re.findall(r"^## \d+\. (.+)$", body, re.M) if h in SECT]
    if heads != SECT:
        P.append(f"agent {name}: not the 10 standard sections in order")
    if "**Does not do" not in body:
        P.append(f"agent {name}: no Does-not-do list")
    if "Standard agent output (sqa-agent-coordination §7)" not in section(body, "Output Format"):
        P.append(f"agent {name}: output format is not the standard output")
    ts = section(body, "Tool and Skill Selection")
    for s in sk:
        if s not in ts:
            P.append(f"agent {name}: preloaded skill {s} not named in Tool and Skill Selection")
    if "**Tools" not in ts:
        P.append(f"agent {name}: no Tools line")
    for bad in banned:
        if bad in t:
            P.append(f"agent {name}: contains '{bad}'")
    if name != "sqa-coordinator" and "Dispatched by sqa-coordinator" not in d:
        P.append(f"agent {name}: description does not say it is dispatched by the coordinator")
    if name not in ("sqa-coordinator", "sqa-checker"):
        tools, dis = meta.get("tools", ""), meta.get("disallowedTools", "")
        if not ((tools and "Agent" not in tools) or "Agent" in dis):
            P.append(f"agent {name}: can start agents (no disallowedTools: Agent)")
    act = section(body, "Activation Conditions")
    for k in ("Activate when", "Do not activate when", "Delegated by", "**Parallel:**"):
        if k not in act:
            P.append(f"agent {name}: Activation Conditions lacks '{k}'")
    if "sqa-quality-gates" not in section(body, "Evidence and Validation"):
        P.append(f"agent {name}: Evidence and Validation does not cite sqa-quality-gates")
    ho = section(body, "Handoff Protocol")
    for k in ("Receives from", "Sends to", "Done when"):
        if k not in ho:
            P.append(f"agent {name}: Handoff Protocol lacks '{k}'")
    if not any(f"**{a}**" in ho for a in APPROVAL):
        P.append(f"agent {name}: Handoff Protocol lacks its approval line (rule 16)")
    idn = section(body, "Agent Identity")
    for k in ("**Primary objective:**", "**Expertise:**", "**Role:**"):
        if k not in idn:
            P.append(f"agent {name}: Agent Identity lacks {k}")
    dn = t.split("**Does not do", 1)[-1].split("\n## ", 1)[0]
    for ref in re.findall(r"(?<![\w-])(sqa-[a-z-]*[a-z])\b", dn):
        if ref not in known:
            P.append(f"{name}: Does-not-do owner {ref} unknown")

for name in DISCOVERING:
    if name not in agents:
        continue
    meta, body = fm(agents[name])
    for e in EVIDENCE_SKILLS:
        if e not in meta.get("skills", []):
            P.append(f"agent {name}: evidence skill {e} not preloaded")
    if "evidence (mandatory, automatic)" not in body.split("> **Team:**", 1)[1].split("\n## ", 1)[0]:
        P.append(f"agent {name}: no mandatory evidence note under the Team line")
    if "COMPLETED" not in section(body, "Handoff Protocol"):
        P.append(f"agent {name}: Done-when lacks the evidence status")
for name in ("sqa-bug-reporter", "sqa-evidence-checker"):
    if "Issue Evidence Workflow" not in agents.get(name, ""):
        P.append(f"{name}: no Issue Evidence Workflow role")

# ---------------------------------------------------------------- coordinator and checker tables
coord = agents.get("sqa-coordinator", "")
rows = list(ownership())
if sorted(rows) != sorted(agents):
    P.append(f"ownership matrix: {len(rows)} rows; missing {set(agents) - set(rows)}")
rt = coord.split("### Routing table", 1)[1].split("**Issue Evidence Workflow**", 1)[0] if "### Routing table" in coord else ""
unrouted = set(agents) - set(agent_names(rt)) - {"sqa-coordinator"}
if unrouted:
    P.append(f"routing table never routes to {sorted(unrouted)}")
for need in ("### Capability index", "### Change-type routing"):
    if need not in coord:
        P.append(f"coordinator: missing '{need}'")
chk = agents.get("sqa-checker", "")
if "**Minimum skill mapping**" in chk:
    table = chk.split("**Minimum skill mapping**", 1)[1].split("**Duplication check", 1)[0]
    for agent, req in re.findall(r"^\| ([a-z-]+) \| ([^|]+) \|$", table, re.M):
        if agent not in agents:
            P.append(f"checker mapping: unknown agent {agent}")
            continue
        if req.startswith("("):
            continue
        have = fm(agents[agent])[0].get("skills", [])
        for r in [x.strip() for x in req.split(",")]:
            if not {"sqa-" + r, "sqa-" + r + "-test"} & set(have):
                P.append(f"checker mapping: {agent} lacks {r}")
    mapped = set(re.findall(r"^\| ([a-z-]+) \|", table, re.M)) - {"Agent"}
    if mapped != set(agents):
        P.append(f"checker mapping misses {set(agents) - mapped}")
if "#### Phase C" in chk:
    pc = chk.split("#### Phase C", 1)[1].split("#### Phase D", 1)[0]
    pcs = set(re.findall(r"^\| ([a-z-]+) \|", pc, re.M)) - {"Agent"}
    if pcs | {"sqa-checker"} != set(agents):
        P.append(f"checker phase C misses {set(agents) - pcs - {'sqa-checker'}}")

# ---------------------------------------------------------------- rules layer and phases
for f in RULE_FILES:
    if f not in RULES:
        P.append(f"rules: missing {f}.md")
for f, need in (("sqa-evidence-integrity", "Issue Evidence Workflow"), ("sqa-evidence-integrity", "Reference column rule"),
                ("sqa-evidence-integrity", "BLOCKED at <step>"), ("sqa-agent-coordination", "9. **Evidence is part of finding.**"),
                ("sqa-agent-coordination", "Agents do not start agents"), ("sqa-agent-coordination", "16. **Approval checkpoints.**"),
                ("sqa-agent-coordination", "the coordinator sends both to sqa-lead"), ("sqa-agent-coordination", "## 3. Phases"),
                ("sqa-quality-gates", "## 1. Confirmed bug"), ("sqa-quality-gates", "## 3. Task completion"),
                ("sqa-quality-gates", "## 6. Phase entry and exit criteria")):
    if need not in RULES.get(f, ""):
        P.append(f"rules/{f}: missing '{need}'")
phase_table = RULES.get("sqa-agent-coordination", "").split("## 3. Phases", 1)[-1].split("\n## ", 1)[0]
for folder, members in re.findall(r"^\| `([\w-]+)/` \| [^|]+ \| ([^|]+) \|$", phase_table, re.M):
    listed = {m.strip() for m in members.split(",")}
    actual = {n for n, h in home.items() if h == folder}
    if listed != actual:
        P.append(f"sqa-agent-coordination §3: folder {folder} lists {sorted(listed ^ actual)} differently from the files")
if not CLAUDE_MD:
    P.append("missing .claude/CLAUDE.md")
if "## 7. Global rules (in `.claude/rules/`)" not in hero:
    P.append("hero: missing the pointer to .claude/rules/")

# ---------------------------------------------------------------- screenshot preservation policy (sqa-evidence-integrity §5)
POLICY = ("All evidence screenshots must preserve 100% of the original visible application information. Blurring, masking, hiding, "
          "redacting, pixelating, or covering any screenshot information is strictly prohibited. Annotations must only highlight "
          "issues without obstructing original content.")
for where, txt in [("CLAUDE.md", CLAUDE_MD)] + [("rules/" + r, RULES.get(r, "")) for r in ("sqa-evidence-integrity", "sqa-core-rules", "sqa-testing-modes")]:
    if POLICY not in txt:
        P.append(f"{where}: the permanent screenshot rule is missing or reworded")
if "## 5. Screenshot preservation policy (zero tolerance)" not in RULES.get("sqa-evidence-integrity", ""):
    P.append("rules/sqa-evidence-integrity: missing §5 Screenshot preservation policy")
NO_NOTE = {"sqa-hero", "sqa-test-strategy", "sqa-cpu-guard", "sqa-test-coverage",
           "sqa-test-data-registry", "sqa-threat-model", "sqa-risk-score", "sqa-dependency-check", "sqa-secret-scan"}  # these capture no screenshots
need_note = [("skill " + n, t) for n, t in skills.items() if n not in NO_NOTE]
need_note += [("agent " + n, t) for n, t in agents.items() if "sqa-screenshot" in fm(t)[0].get("skills", [])
              or n in ("sqa-checker", "sqa-failure-analyst", "sqa-report-writer")]
for name, t in need_note:
    note = t.split("> **Screenshot Information Preservation Rule (mandatory):**", 1)[-1].split("\n\n", 1)[0] if "Preservation Rule (mandatory)" in t else ""
    if "Never blur, mask, hide, redact, pixelate" not in note or "Zero tolerance" not in note or "sqa-evidence-integrity §5" not in note:
        P.append(f"{name}: no complete Screenshot Information Preservation Rule note")
if "| **Any screenshot captured, annotated, combined or compared as evidence**" not in hero:
    P.append("hero §6: no route from every evidence screenshot to sqa-screenshot")
if not (SK / "sqa-screenshot/scripts/evidence_image.py").exists() or "evidence_image.py" not in skills.get("sqa-screenshot", ""):
    P.append("sqa-screenshot: the tool scripts/evidence_image.py is missing or not used")
for name, t in alltexts:                                   # wording that would allow masking (images or text) or covering again
    for b in (r"[Mm]ask dynamic (content|regions)", r"([Ss]ecrets?|[Tt]okens?|[Pp]asswords?|[Kk]eys)( are| is)? masked", r"render[^.\n]{0,60}\(?masked\)?",
              r"(translucent|semi-transparent) (fill|highlight)", r"(blur|redact|pixelate) (the |any |all )?(sensitive|personal|confidential|private)",
              r"[Mm]ask (secrets|tokens|passwords|them|every secret|personal data)", r"\*\*\*\*[a-z]", r"\bmasked (request|response|before|result|excerpt)",
              r"If the label covers anything relevant"):
        if re.search(b, t):
            P.append(f"{name}: wording that allows masking evidence or covering a screenshot /{b}/")

# ---------------------------------------------------------------- test data retention policy
KEEP = ("A test execution is not permission to delete test data. Test data must remain available for debugging, defect investigation, "
        "regression testing, and future bug reproduction. Preserve first, clean up only with explicit authorization.")
TD, TDR = "sqa-test-data-registry", RULES.get("sqa-test-data-preservation", "")
for where, txt in (("rules/sqa-test-data-preservation", TDR), ("rules/sqa-core-rules", RULES.get("sqa-core-rules", "")), ("CLAUDE.md", CLAUDE_MD)):
    if KEEP not in txt:
        P.append(f"{where}: the permanent test-data rule is missing or reworded")
for need in ("## 1. No automatic deletion", "## 2. What may still be cleaned up", "## 3. Registry", "## 4. Statuses", "## 5. When a test fails",
             "## 6. Credentials", "## 7. Deletion", "**A person approved it explicitly,**", "**No registry, no creation.**"):
    if need not in TDR:
        P.append(f"rules/sqa-test-data-preservation: missing '{need}'")
tool = SK / TD / "scripts/test_data_registry.py"
if not tool.exists() or not (SK / TD / "scripts/scan_cleanup.py").exists():
    P.append(f"{TD}: a tool in scripts/ is missing")
else:
    in_tool = set(re.findall(r'"([A-Z_]{6,})"', read(tool).split("STATUSES = (", 1)[-1].split(")", 1)[0]))
    in_rule = set(re.findall(r"^\| `([A-Z_]+)` \|", TDR.split("## 4. Statuses", 1)[-1].split("\n## ", 1)[0], re.M))
    if in_tool != in_rule or len(in_rule) != 7:
        P.append(f"test-data statuses differ between the rule and the tool: {sorted(in_tool ^ in_rule)}")
USES_DATA = DISCOVERING + ["sqa-coordinator", "sqa-test-planner", "sqa-test-data-manager", "sqa-environment-checker",
                           "sqa-evidence-checker", "sqa-automation-reviewer", "sqa-failure-analyst", "sqa-bug-reporter"]
for name in USES_DATA:
    if TD not in fm(agents.get(name, ""))[0].get("skills", []):
        P.append(f"agent {name}: {TD} not preloaded")
    if "sqa-test-data-preservation §" not in agents.get(name, ""):
        P.append(f"agent {name}: no step or rule that cites sqa-test-data-preservation")
for name in DISCOVERING:
    if "> **Test data (mandatory, automatic):**" not in agents.get(name, ""):
        P.append(f"agent {name}: no mandatory test-data note under the Team line")
if "| **Any test data created, used, changed, or asked to be deleted**" not in hero:
    P.append(f"hero §6: no route from test data to {TD}")
for need in ("run `init`", "delete nothing (sqa-test-data-preservation)", "deleted without an approval", "the user approves the listed entities"):
    if need not in agents.get("sqa-coordinator", ""):
        P.append(f"coordinator: test-data step missing '{need}'")
if ".env.test-data.local" not in read(REPO / ".gitignore"):
    P.append(".gitignore: the test-data registry is not ignored")
for name, t in alltexts:                                   # wording that would bring back automatic cleanup, or credentials in reports
    if name == "docs/QA-REORGANIZATION-REPORT.md":         # history of an earlier change
        continue
    for b in (r"never leave data behind", r"remove self-created records", r"[Rr]estore or clean up", r"authorised cleanup", r"[Dd]ata (left behind|is restored)",
              r"\bcleanup of what the test created", r"[Cc]lean(ing|s)? up (only )?(the )?(QA-created|authorised|created|its) ", r"restore them afterwards",
              r"(delete|remove)s? (the )?(test|created) (users?|accounts?|data|records?) (after|at the end of) (the |each |every )?(test|run|suite)",
              r"([Ss]ecrets|[Tt]okens|[Pp]asswords)[^.;\n]{0,40} (stay|are reported|are shown) as recorded", r"passwords, tokens and keys included"):
        if re.search(b, t):
            P.append(f"{name}: wording that allows automatic cleanup or written-out credentials /{b}/")

# ---------------------------------------------------------------- testing modes and testing memory
TM = RULES.get("sqa-testing-modes", "")
for need in ("## 1. Mode selection", "## 2. Testing Mode", "## 3. Automation Code Generation Mode", "## 4. Automation Review Mode",
             "## 5. Automation Execution Mode", "## 6. Test execution memory", "**No automatic switching:**",
             "Testing memory: NOT SAVED"):
    if need not in TM:
        P.append(f"rules/sqa-testing-modes: missing '{need}'")
hero7 = hero.split("## 7. Global rules", 1)[-1].split("\n## 8.", 1)[0]
for f in RULES:
    for where, txt in (("sqa-core-rules header", RULES.get("sqa-core-rules", "").split("\n## 1.", 1)[0]),
                       ("hero §7", hero7), ("CLAUDE.md", CLAUDE_MD), ("README", README)):
        if f"`{f}.md`" not in txt and not (where.startswith("sqa-core-rules") and f == "sqa-core-rules"):
            P.append(f"{where}: does not list {f}.md")
for name, t in agents.items():
    team = re.search(r"> \*\*Team:\*\* (.*)", t)
    if team and not all(f in team.group(1) for f in RULES):
        P.append(f"agent {name}: Team line does not name every rules file")
for name in AUTO_AGENTS:
    meta, body = fm(agents.get(name, ""))
    d = meta.get("description", "")
    if "sqa-testing-modes" not in d or "never in Testing Mode" not in d:
        P.append(f"agent {name}: description does not limit it to an explicit automation mode")
    if "Testing Mode" not in section(body, "Activation Conditions").split("Do not activate when", 1)[-1]:
        P.append(f"agent {name}: Do-not-activate list lacks Testing Mode")
cbody = fm(coord)[1]
if "sqa-testing-modes §1" not in section(cbody, "Execution Workflow").split("\n2. ", 1)[0]:
    P.append("coordinator: step 1 does not classify the mode")
if "Mode: <mode>" not in cbody:
    P.append("coordinator: the task brief lacks the mode")
for row in re.findall(r"^\|.*\|$", cbody, re.M):
    if any(a in row for a in AUTO_AGENTS) and not re.search(r"[Mm]ode", row):
        P.append(f"coordinator: a row dispatches automation without naming its mode: {clip(row, 80)}")
if "**Testing memory:** after the review" not in section(cbody, "Execution Workflow"):
    P.append("coordinator: run close does not save the testing memory after the review")
if "sqa-testing-modes §6" not in agents.get("sqa-report-writer", ""):
    P.append("sqa-report-writer: no run summary for the testing memory")
for name, t in agents.items():
    if any("Automation Execution Mode" not in t[m.end():m.end() + 140]
           for m in re.finditer(r"or the project's (automation|own tools)", t)):
        P.append(f"agent {name}: offers the project's automation without a mode (sqa-testing-modes §2)")
if "sqa-testing-modes" not in next((l for l in skills.get("sqa-test-strategy", "").splitlines()
                                if l.startswith("| | Manual vs automated")), ""):
    P.append("strategist: the manual-vs-automated row is not mode-gated")
for name, t in alltexts:
    if "artifacts/regression/history.md" in t and name not in ("rules/sqa-testing-modes", "docs/QA-REORGANIZATION-REPORT.md"):
        P.append(f"{name}: writes regression history outside the testing memory")

# ---------------------------------------------------------------- Drive and strategist essentials
dv = skills.get("sqa-drive-upload", "")
for need in ("def reference_links", "def bad_reference_lines", "DRIVE_RE", "file:///"):
    if need not in dv:
        P.append(f"sqa-drive-upload: missing {need}")
ST = "sqa-test-strategy"
for need in ("### 4.1 Risk level", "### 4.2 Decision rules", "### 4.3 Method catalogue", "### 4.4 Sequence rules",
             "### Testing Strategy Report", "**Short form**", "**Time box.**"):
    if need not in skills.get(ST, ""):
        P.append(f"strategist: missing '{need}'")
inv = hero_inventory()
for s in skills:
    if s not in inv:
        P.append(f"hero §5 inventory lacks {s} (or its Runs column)")
for a in ("sqa-architect", "sqa-test-planner"):
    if ST not in fm(agents.get(a, ""))[0].get("skills", []):
        P.append(f"{a}: strategist not preloaded")

# ---------------------------------------------------------------- README and docs
m = re.search(r"## Skills \((\d+)\)", README)
if not m or int(m.group(1)) != len(skills):
    P.append(f"README: skill count {m and m.group(1)} != {len(skills)}")
m = re.search(r"## Agents \((\d+)\)", README)
if not m or int(m.group(1)) != len(agents):
    P.append(f"README: agent count {m and m.group(1)} != {len(agents)}")
for s in list(skills) + list(agents):
    if f"`{s}`" not in README:
        P.append(f"README lacks {s}")
for f in DOC_FILES:
    if not (DOCS / f).exists():
        P.append(f"docs/{f} missing")
for f in ("QA-AGENT-ARCHITECTURE.md", "QA-EXECUTION-WORKFLOW.md", "QA-QUALITY-GATES.md", "QA-ORCHESTRATION-GUIDE.md"):
    if (DOCS / f).exists() and "```mermaid" not in read(DOCS / f):
        P.append(f"docs/{f}: no Mermaid diagram")
if MAPPING.exists() and read(MAPPING) != generate_mapping():
    P.append("docs/AGENT-SKILL-MAPPING.md is stale: run with --write-mapping")

# ---------------------------------------------------------------- naming standard
everything = [("agent", n) for n in agents] + [("skill", n) for n in skills] + [("rule", n) for n in RULES]
names_used = [n for _, n in everything]
for kind, n in everything:
    if not re.fullmatch(NAME, n):
        P.append(f"{kind} {n}: not in the form sqa-<name>, lower-case kebab-case")
    if len(n) > 30:
        P.append(f"{kind} {n}: longer than 30 characters")
    if names_used.count(n) > 1:
        P.append(f"{kind} {n}: the name is used more than once across agents, skills and rules")
if set(RULES) != set(RULE_FILES):
    P.append(f"rules: files and RULE_FILES differ: {sorted(set(RULES) ^ set(RULE_FILES))}")
pairs = re.findall(r"^\| `([\w-]+)(?:\.md)?` \| `([\w-]+)(?:\.md)?` \|$", read(NAME_MAP), re.M) if NAME_MAP.exists() else []
OLD = {o for o, _ in pairs}
if len(OLD) != 97 or len({n for _, n in pairs}) != 97:
    P.append(f"name map: {len(OLD)} old names, {len({n for _, n in pairs})} new names, expected 97 pairs")
for o, n in pairs:
    if n not in known:
        P.append(f"name map: {o} points to {n}, which does not exist")
if OLD:
    old_re = re.compile(r"(?<![\w-])(" + "|".join(sorted(map(re.escape, OLD), key=len, reverse=True)) + r")(?!\w|-[A-Za-z0-9])")
    own = [(f.relative_to(REPO).as_posix(), read(f)) for g in (".claude/**/*", "scripts/*.py") for f in sorted(REPO.glob(g))
           if f.is_file() and f.suffix in (".md", ".py", ".json") and f != NAME_MAP and not f.name.startswith("test_")]  # tests use old names as seeds
    for name, t in own + [(n, t) for n, t in alltexts if n.startswith("docs/") and "REORGANIZATION" not in n] + [("README", README)]:
        if name in ("README", ".claude/CLAUDE.md", "scripts/validate_qa_system.py"):
            t = t.replace("qa-functional-testing", "")            # the one example of an old name
        for o in sorted(set(old_re.findall(t))):
            P.append(f"{name}: old name {o}")
        if re.search(r"(?<![\w-])qa-[a-z*<]", t.replace("qa-evidence", "")) and not name.startswith("scripts/"):  # "qa-evidence" is a key inside images
            P.append(f"{name}: a name that starts with qa-")

# ---------------------------------------------------------------- security testing
SEC, SS = "sqa-security-scope", RULES.get("sqa-security-scope", "")
SEC_RULE = "Security testing must be authorized, scoped and non-destructive by default. What is not in the recorded scope is not tested."
for where, txt in (("rules/" + SEC, SS), ("CLAUDE.md", CLAUDE_MD)):
    if SEC_RULE not in txt:
        P.append(f"{where}: the permanent security rule is missing or reworded")
for need in ("## 1. Scope and authorisation", "## 2. Safe testing", "## 3. Finding classes", "## 4. Confirmation", "## 5. Severity and scoring",
             "## 6. Secrets, personal data and evidence", "## 7. Who does what", "## 8. Reporting and follow-up", "**Never, whatever the authorisation:**", "**Stop at once,**"):
    if need not in SS:
        P.append(f"rules/{SEC}: missing '{need}'")
CLASSES = ["Confirmed Vulnerability", "Potential Vulnerability", "Security Observation", "Not Reproducible", "Blocked"]
if re.findall(r"^\| \*\*([^*]+)\*\* \|", SS.split("## 3. Finding classes", 1)[-1].split("\n## ", 1)[0], re.M) != CLASSES:
    P.append(f"rules/{SEC}: §3 does not define exactly the five classes")
SEC_AGENTS = ["sqa-security-lead", "sqa-web-security", "sqa-api-security", "sqa-business-security", "sqa-mobile-security", "sqa-vulnerability-checker"]
for name in SEC_AGENTS:
    t = agents.get(name, "")
    for need in ("sqa-security-scope §1", "security_scope.py", "Authorisation first", "sqa-security-scope §2"):
        if need not in t:
            P.append(f"agent {name}: security agent without '{need}'")
duties = SS.split("## 7. Who does what", 1)[-1].split("\n## ", 1)[0]
for name in SEC_AGENTS:
    if name not in duties:
        P.append(f"rules/{SEC}: §7 does not name {name}")
SEC_SKILLS = ["sqa-threat-model", "sqa-risk-score", "sqa-login-security-test", "sqa-session-security-test", "sqa-tenant-isolation-test", "sqa-web-security-test",
              "sqa-api-security-test", "sqa-injection-test", "sqa-security-config-test", "sqa-data-exposure-test", "sqa-business-security-test",
              "sqa-upload-security-test", "sqa-dependency-check", "sqa-secret-scan", "sqa-mobile-security-test"]
TWELVE = SEC_SKILLS + ["sqa-reliability-test", "sqa-backup-recovery-test", "sqa-data-migration-test", "sqa-contract-test", "sqa-websocket-test", "sqa-notification-test",
                       "sqa-audit-trail-test", "sqa-file-test"]                          # skills that carry the 12 required items
for name in TWELVE:
    t = skills.get(name, "")
    for need in ("**Preconditions:**", "| Positive |", "| Negative |", "| Boundary / edge |", "**Failure classification:**", "**Evidence:**", "**Reporting:**"):
        if need not in t:
            P.append(f"skill {name}: missing '{need}'")
for name in SEC_SKILLS:
    if SEC not in skills.get(name, ""):
        P.append(f"skill {name}: does not cite {SEC}")
    if name not in {s for a in SEC_AGENTS for s in fm(agents.get(a, ""))[0].get("skills", [])}:
        P.append(f"skill {name}: no security agent preloads it")
for sk_name, tool_name in (("sqa-threat-model", "security_scope.py"), ("sqa-risk-score", "cvss31.py"), ("sqa-secret-scan", "scan_secrets.py"),
                           ("sqa-security-config-test", "check_http_security.py")):
    if not (SK / sk_name / "scripts" / tool_name).exists() or tool_name not in skills.get(sk_name, ""):
        P.append(f"{sk_name}: the tool scripts/{tool_name} is missing or not used")
if (SK / "sqa-threat-model/scripts/security_scope.py").exists():
    gate = read(SK / "sqa-threat-model/scripts/security_scope.py")
    cats = {c for var in ("\nCATEGORIES = (", "\nRESTRICTED = (") for c in re.findall(r'"([a-z-]+)"', gate.split(var, 1)[-1].split(")", 1)[0])}
    in_rule = set(re.findall(r"`([a-z-]+)`", "".join(l.split("|")[1] for l in SS.split("| Category | Allows |", 1)[-1].split("\n\n", 1)[0].splitlines() if l.startswith("| `"))))
    if cats != in_rule or len(in_rule) != 12:
        P.append(f"security categories differ between the rule and the scope gate: {sorted(cats ^ in_rule)}")

# ---------------------------------------------------------------- final report: 18 parts
PARTS = ["Executive Summary", "Testing Scope", "Environment Details", "Testing Methodology", "Test Execution Summary", "Passed Tests", "Failed Tests", "Blocked Tests",
         "Not Executed Tests", "Confirmed Bugs", "Security Findings", "Severity and Risk Assessment", "Evidence References", "Reproduction Instructions",
         "Regression Impact", "Coverage Analysis", "Recommendations", "Release Readiness Assessment"]
report = hero.split("## 13.", 1)[-1].split("\n## 14. Skill authoring", 1)[0]
parts = re.findall(r"^## (\d+)\. (.+)$", report.split("```", 1)[-1].split("```", 1)[0], re.M)
if parts != [(str(i), p) for i, p in enumerate(PARTS, 1)]:
    P.append(f"hero §13: the final report does not have the 18 parts in order ({len(parts)} found)")
for name, t in alltexts:
    if re.search(r"\b(14|fourteen)[- ]part", t) and "REORGANIZATION" not in name:
        P.append(f"{name}: old wording of a 14-part report")

print("\n".join(sorted(set(P))) if P else "NO PROBLEMS")
print("problems:", len(set(P)))
sys.exit(1 if P else 0)
