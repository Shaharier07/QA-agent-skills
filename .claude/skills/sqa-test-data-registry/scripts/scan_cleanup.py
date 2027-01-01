#!/usr/bin/env python3
"""Find test automation that deletes business data in its cleanup (sqa-test-data-preservation §1, §2).

    python3 scan_cleanup.py PATH [PATH ...]     point it at the test folders and the CI files

Read-only. It knows the usual shapes in Playwright, Cypress, Selenium, k6, Postman/Newman collections,
REST Assured, pytest, JUnit/TestNG/NUnit, SQL fixtures and CI pipelines.

    BLOCK    a destructive call inside a teardown, fixture cleanup or pipeline cleanup, or a wipe of a database
    REVIEW   a destructive call elsewhere: it may be the feature under test; or a cleanup helper whose name does not
             say what it removes, such as cleanup() or reset(). A person or agent reads it

Closing a browser, page, context or driver and clearing cookies, storage, mocks or temporary files is harmless
and is not reported. It is a text search with block tracking, not a compiler: a helper with an unusual name, or a
deletion hidden in another package, can escape it. A clean result does not replace reading the fixtures.

Exit codes: 0 no BLOCK, 1 at least one BLOCK, 2 wrong input.
"""
import json
import pathlib
import re
import sys

CODE = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".java", ".kt", ".groovy", ".cs", ".php", ".go", ".scala"}
HASH = {".py", ".rb", ".sh", ".bash", ".yml", ".yaml", ".robot", ".feature"}
OTHER = {".sql", ".json"}
SKIP = {"node_modules", ".git", "vendor", "dist", "build", "target", ".venv", "venv", "artifacts", "SQA-Evidence", ".claude", "__pycache__"}

HTTP = re.compile(
    r"""\b(?:request|requests|api\w*|client|http|https|axios|agent|supertest|session|httpx|got|ky|ctx|\w+(?:Api|Client|Request|Context))(?:\([^()]*\))?\s*\.\s*(?:delete|del)(?:Async)?\s*\("""
    r"""|\.\s*delete\s*\(\s*[fr]?["'`](?:/|https?:|\$\{|\{)"""
    r"""|\bmethod["']?\s*[:=]\s*["'`]delete["'`]"""
    r"""|\bcy\s*\.\s*request\s*\(\s*["'`]delete["'`]"""
    r"""|\bcurl\b[^\n]*(?:-X\s*|--request[ =])["']?delete\b"""
    r"""|\b(?:Http)?Method\.DELETE\b|\bnew\s+HttpDelete\s*\(""", re.I)
WIPE = re.compile(
    r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b|\bTRUNCATE\s+TABLE\b|\bdropDatabase\s*\(|\bmigrate\s+reset\b|\bmigrate:(?:fresh|reset|refresh)\b"
    r"|\bdb:(?:wipe|reset|drop)\b|\bflushall\b|\bflushdb\b", re.I)
WIPE_SQL = re.compile(r"\bTRUNCATE\s+[\w\"`.]+")
ROWS = re.compile(r"\bDELETE\s+FROM\b|\.\s*(?:deleteMany|deleteOne|destroyAll|deleteAll)\s*\(|\bcompose\s+down\b[^\n]*(?:\s-v\b|--volumes)|\bRefreshDatabase\b", re.I)
HELPER = re.compile(r"\b((?:delete|remove|destroy|purge|wipe|clean_?up|clear|reset)[A-Za-z_]*)\s*\(", re.I)
HARMLESS = re.compile(r"cookie|storage|cache|listener|permission|route|mock|intercept|stub|spy|timer|context|browser|page|driver|session|window|te?mp"
                      r"|screenshot|video|trace|download|file|dir|folder|handler|attribute|class|element|module|log|report|geolocation|clock", re.I)

VAGUE = re.compile(r"(?:remove|clean_?up|clear|reset)_?", re.I)  # the whole name: it may only unmount or empty something in memory
UI_DELETE = re.compile(r"""["'`/][^"'`\n]*\b(?:delete|remove)\b[^"'`\n]*["'`/].*\.\s*(?:click|tap|press|dispatchEvent)\s*\(""", re.I)

HOOK_CALL = re.compile(r"(?<![\w.])(?:test\.|this\.)?(?:afterEach|afterAll|after|teardown|tearDown|onTestFinished|addCleanup)\s*\(")
HOOK_FUNC = re.compile(r"\b(?:function|fun|func|def|void|Task|async)\s+(?:\([^)]*\)\s*)?\w*(?:teardown|clean_?up)\w*\s*\(", re.I)
HOOK_MARK = re.compile(r"@(?:After|AfterEach|AfterAll|AfterClass|AfterMethod|AfterTest|AfterSuite)\b|\[(?:TearDown|OneTimeTearDown|TestCleanup|ClassCleanup)\]")
PY_HOOK = re.compile(r"^(\s*)(?:async\s+)?def\s+\w*(?:teardown|tear_down|clean_?up)\w*\s*\(", re.I)
CI_KEY = re.compile(r"^(\s*)(?:-\s+)?(?:after_script|post|cleanup|teardown|always)\s*:", re.I)
CLEAN_NAME = re.compile(r"tear-?_?down|clean-?_?up|purge|wipe", re.I)


def blank(text, spans):
    out = list(text)
    for a, b in spans:
        for i in range(a, b):
            if out[i] != "\n":
                out[i] = " "
    return "".join(out)


def strip_comments(text, suffix):
    if suffix in CODE:
        # strings are matched first so that "https://..." is not taken for a comment
        token = r"\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\]|\\.)*`|(//[^\n]*|/\*.*?\*/)"
    elif suffix == ".sql":
        token = r"'(?:[^'\n])*'|(--[^\n]*|/\*.*?\*/)"
    else:
        token = r"\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*'|((?:^|(?<=\s))\#[^\n]*)"
    return blank(text, [m.span(1) for m in re.finditer(token, text, re.S | re.M) if m.group(1)])


def strip_strings(text):
    return blank(text, [(m.start() + 1, m.end() - 1) for m in re.finditer(r"\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\]|\\.)*`", text)])


def block_end(bare, start):
    """End of the call or function body that starts at `start`: brackets balanced, body included."""
    depth, body = 0, False
    for i in range(start, len(bare)):
        c = bare[i]
        if c in "({[":
            depth += 1
            body = body or c == "{"
        elif c in ")}]":
            depth -= 1
            if depth < 0:
                return i
            if depth == 0 and (body or not re.match(r"[^;\n]{0,80}\{", bare[i + 1:i + 82])):
                return i
    return len(bare)


def cleanup_lines(text, bare, suffix, path):
    """Line numbers (from 1) that belong to a teardown, a fixture's cleanup or a pipeline's cleanup."""
    n = text.count("\n") + 1
    if CLEAN_NAME.search(path.name):
        return set(range(1, n + 1))
    lines, out = text.split("\n"), set()

    def line_of(pos):
        return text.count("\n", 0, pos) + 1
    if suffix in CODE:
        for pattern in (HOOK_CALL, HOOK_FUNC, HOOK_MARK):
            for m in pattern.finditer(bare):
                start = m.start() if pattern is not HOOK_MARK else max(bare.find("(", m.end()), m.end())
                out |= set(range(line_of(m.start()), line_of(block_end(bare, start)) + 1))
        for m in re.finditer(r"\bawait\s+use\s*\(", bare):  # Playwright fixture: what follows use() is its cleanup
            after = block_end(bare, m.start()) + 1
            out |= set(range(line_of(after), line_of(block_end(bare, after)) + 1))
    elif suffix in (".py", ".rb", ".robot"):
        def indented(first, width):
            last = first
            for j in range(first + 1, n):
                if lines[j].strip():
                    if len(lines[j]) - len(lines[j].lstrip()) <= width:
                        break
                    last = j
            return set(range(first + 1, last + 2))
        for i, line in enumerate(lines):
            m = PY_HOOK.match(line)
            if m:
                out |= indented(i, len(m.group(1)))
            if re.match(r"\s+yield\b", line):  # pytest fixture: everything after the yield, up to the end of the function
                body = next((len(p) - len(p.lstrip()) for p in reversed(lines[:i]) if re.match(r"\s*(async\s+)?def\s", p)), 0)
                out |= {k for k in indented(i, body) if k > i + 1}
            if re.search(r"\.addCleanup\(|\.addfinalizer\(|\bafter\b.*\bdo\b", line):
                out |= {i + 1} | (indented(i, len(line) - len(line.lstrip())) if line.rstrip().endswith(("do", "(")) else set())
    elif suffix in (".yml", ".yaml"):
        for i, line in enumerate(lines):
            m = CI_KEY.match(line)
            step = "always()" in line
            if not (m or step):
                continue
            first, width = i, len(line) - len(line.lstrip())
            if step:  # the whole step that runs "always"
                while first and not lines[first].lstrip().startswith("- "):
                    first -= 1
                width = len(lines[first]) - len(lines[first].lstrip())
            last = first
            for j in range(first + 1, n):
                if lines[j].strip():
                    indent = len(lines[j]) - len(lines[j].lstrip())
                    if indent < width or (indent == width and not (m and not step and lines[j].lstrip().startswith("- "))):
                        break
                    last = j
            out |= set(range(first + 1, last + 2))
    return out


def scan_postman(data):
    def walk(items, trail):
        for it in items or []:
            here = trail + [str(it.get("name", "?"))]
            if "item" in it:
                yield from walk(it["item"], here)
            req = it.get("request")
            if isinstance(req, dict) and str(req.get("method", "")).upper() == "DELETE":
                level = "BLOCK" if any(CLEAN_NAME.search(p) for p in here) else "REVIEW"
                yield level, " / ".join(here), "HTTP DELETE request in a collection"
            for ev in it.get("event") or []:
                code = "\n".join((ev.get("script") or {}).get("exec") or [])
                if re.search(r"sendRequest", code) and HTTP.search(code):
                    yield "BLOCK", " / ".join(here), "HTTP DELETE sent from a collection script"
    yield from walk(data.get("item"), [])


def scan_file(path):
    try:
        raw = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return
    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            data = json.loads(raw)
        except ValueError:
            return
        if isinstance(data, dict) and isinstance(data.get("item"), list):
            yield from scan_postman(data)
        elif isinstance(data, dict) and isinstance(data.get("scripts"), dict):
            for k, v in data["scripts"].items():
                if WIPE.search(str(v)) or ROWS.search(str(v)) or HTTP.search(str(v)):
                    yield ("BLOCK" if CLEAN_NAME.search(k) or k.startswith("post") else "REVIEW"), f"scripts.{k}", str(v)[:160]
        return
    text = strip_comments(raw, suffix)
    cleanup = cleanup_lines(text, strip_strings(text), suffix, path)
    for i, line in enumerate(text.split("\n"), 1):
        inside = i in cleanup
        if WIPE.search(line) or WIPE_SQL.search(line):
            yield "BLOCK", i, line.strip()[:160]
        elif HTTP.search(line) or ROWS.search(line):
            yield ("BLOCK" if inside else "REVIEW"), i, line.strip()[:160]
        elif inside and not HOOK_FUNC.search(line) and not PY_HOOK.match(line):
            names = [m.group(1) for m in HELPER.finditer(line) if not HARMLESS.search(m.group(1))
                     and not HARMLESS.search(line[max(0, m.start() - 25):m.start()])]
            if UI_DELETE.search(line) or any(not VAGUE.fullmatch(name) for name in names):
                yield "BLOCK", i, line.strip()[:160]
            elif names:
                yield "REVIEW", i, line.strip()[:160]


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    found, files = [], 0
    for arg in argv:
        root = pathlib.Path(arg)
        if not root.exists():
            print(f"ERROR: {root} does not exist", file=sys.stderr)
            return 2
        for f in [root] if root.is_file() else sorted(root.rglob("*")):
            inside = f.relative_to(root).parts if f != root else ()
            if f.is_file() and f.suffix.lower() in CODE | HASH | OTHER and not SKIP & set(inside):
                files += 1
                found += [(level, f, where, what) for level, where, what in scan_file(f)]
    for level, f, where, what in sorted(found, key=lambda x: x[0]):
        print(f"{level:6} {f}:{where}: {what}")
    blocks = sum(1 for x in found if x[0] == "BLOCK")
    print(f"files {files} · BLOCK {blocks} · REVIEW {len(found) - blocks}")
    return 1 if blocks else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
