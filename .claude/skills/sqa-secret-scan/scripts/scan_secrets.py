#!/usr/bin/env python3
"""Find secrets written into project files. It never prints a secret, and never uses one.

    scan_secrets.py [PATH ...]            files of a Git project that are tracked, or could be committed
    scan_secrets.py --history N [PATH]    also the lines added by the last N commits
    scan_secrets.py --context N [PATH]    also N lines around each finding, with every possible value cut out

Output per finding: file:line, type, the variable name when there is one, and the length of the value.
Files that Git ignores are not scanned: a local .env is where secrets belong. Outside Git, every file is,
except generated and third-party folders, which are listed.
Everything that could not be read is counted and listed, so silence is never taken for "clean".
Exit codes: 0 nothing found, 1 findings, 2 a path could not be scanned at all.
"""
import argparse
import math
import os
import re
import subprocess
import sys

MAX_BYTES = 2_000_000
SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "__pycache__", "dist", "build", ".next", "Pods"}
TYPES = [
    ("private key", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----")),
    ("AWS access key ID", re.compile(r"(?<![A-Z0-9])((?:AKIA|ASIA)[A-Z0-9]{16})(?![A-Z0-9])")),
    ("GitHub token", re.compile(r"(?<![A-Za-z0-9_])(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})")),
    ("Slack token", re.compile(r"(?<![A-Za-z0-9])(xox[abeoprs]-[A-Za-z0-9-]{10,})")),
    ("Stripe live key", re.compile(r"(?<![A-Za-z0-9_])((?:sk|rk)_live_[A-Za-z0-9]{16,})")),
    ("Google API key", re.compile(r"(?<![A-Za-z0-9_-])(AIza[A-Za-z0-9_-]{35})(?![A-Za-z0-9_-])")),
    ("JSON Web Token", re.compile(r"(?<![A-Za-z0-9_-])(eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,})")),
    ("password in a connection URL", re.compile(r"[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:([^\s/@'\"]{3,})@[^\s'\"]+", re.I)),
]
NAME = r"[A-Za-z0-9_.-]*(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?key|private[_-]?key|auth[_-]?token|access[_-]?token|client[_-]?secret)[A-Za-z0-9_-]*"
QUOTED = re.compile(r"(?P<name>" + NAME + r")[\"']?\s*(?:=>|:=|=|:)\s*(?P<q>[\"'`])(?P<value>[^\"'`\n]{6,})(?P=q)", re.I)
ENV_LINE = re.compile(r"^\s*(?:export\s+)?(?P<name>" + NAME + r")\s*[=:]\s*(?P<value>[^\s\"'#][^\s#]{5,})\s*(?:#.*)?$", re.I)
ENV_FILE = re.compile(r"(^|/)(\.env[^/]*|[^/]*\.(env|properties|ini|cfg|conf|ya?ml|toml))$", re.I)
PLACEHOLDER = re.compile(r"^(?:x+|\*+|\.+|-+|changeme|change[_-]me|replace[_-]?me|your[_ -].*|example.*|sample.*|dummy.*|placeholder.*|"
                         r"test(?:ing)?|password|secret|null|none|undefined|true|false|todo.*|<.*>|\[.*\]|\{\{.*\}\}|\$\{.*\}|\$[A-Za-z_(].*|%.*%|process\.env.*|os\.environ.*|env\(.*)$", re.I)


def entropy(s):
    return -sum(p * math.log2(p) for p in (s.count(c) / len(s) for c in set(s))) if s else 0.0


def looks_real(name, value):
    value = value.strip()
    if PLACEHOLDER.match(value) or re.search(r"\s", value):
        return False
    if re.fullmatch(r"[A-Za-z_]+(?:[.:/-][A-Za-z_]+)+", value):   # a config path, a CSS class, a translation key
        return False
    if re.search(r"passw|pwd", name, re.I):
        return True
    return len(value) >= 12 and entropy(value) >= 3.0


def findings_in_line(line, env_like):
    out, spans = [], []
    for kind, rx in TYPES:
        for m in rx.finditer(line):
            value = m.group(1) if m.groups() else ""
            if value and PLACEHOLDER.match(value):
                continue
            spans.append(m.span())
            out.append((kind, "", len(value)))
    for rx in (QUOTED, ENV_LINE) if env_like else (QUOTED,):
        for m in rx.finditer(line):
            s, e = m.span("value")
            if any(a < e and s < b for a, b in spans) or not looks_real(m.group("name"), m.group("value")):
                continue
            spans.append((s, e))
            out.append(("hard-coded credential", m.group("name").strip("._-"), e - s))
    return out


CUT = "<value not shown>"
LONG = re.compile(r"(?=[A-Za-z0-9+/=_.-]*\d)(?=[A-Za-z0-9+/=_.-]*[A-Za-z])[A-Za-z0-9+/=_-]{10,}")


def without_values(line):
    """The line with everything that could be a secret cut out: rather too much than too little."""
    for rx in (QUOTED, ENV_LINE):
        line = rx.sub(lambda m: m.group(0).replace(m.group("value"), CUT), line)
    for _, rx in TYPES:
        line = rx.sub(CUT, line)
    return LONG.sub(CUT, line)


def context(f, n, around):
    with open(f, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    key = False
    for i, line in enumerate(lines, 1):
        start = "-----BEGIN" in line and "PRIVATE KEY" in line
        if abs(i - n) <= around:
            print(f"    {i}: {'<private key not shown>' if key or start else without_values(line)[:200]}")
        key = (key or start) and "-----END" not in line


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def files_of(path):
    """(list of files, 'git' or 'folder')"""
    if os.path.isfile(path):
        return [path], "file"
    listed = git(path, "ls-files", "-co", "--exclude-standard", "-z")
    if listed is not None:
        gone = {f for f in (git(path, "ls-files", "-d", "-z") or "").split("\0") if f}  # tracked, but deleted in the working folder
        if gone:
            print(f"note: {len(gone)} tracked file(s) under {path} no longer exist in the working folder; only --history reads them", file=sys.stderr)
        return [os.path.join(path, f) for f in listed.split("\0") if f and f not in gone], "git"
    found = []
    for root, dirs, names in os.walk(path):
        for d in sorted(SKIP_DIRS & set(dirs)):
            print(f"not scanned: {os.path.join(root, d)} (generated or third-party folder)", file=sys.stderr)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        found += [os.path.join(root, n) for n in sorted(names)]
    return found, "folder"


def scan_file(f):
    """list of (line number, kind, name, length), or a string that says why it was skipped"""
    try:
        if os.path.islink(f):
            return "symbolic link"
        if os.path.getsize(f) > MAX_BYTES:
            return "larger than 2 MB"
        with open(f, "rb") as fh:
            data = fh.read()
    except OSError as e:
        return e.strerror or "unreadable"
    if b"\0" in data[:8000]:
        return "binary"
    env_like = bool(ENV_FILE.search(f.replace(os.sep, "/")))
    return [(n, *hit) for n, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1)
            for hit in findings_in_line(line, env_like)]


def scan_history(path, commits):
    log = git(path, "log", f"-{commits}", "-p", "--unified=0", "--no-color", "--no-ext-diff", "--format=commit %h")
    if log is None:
        return None
    out, commit, name = [], "", ""
    for line in log.splitlines():
        if line.startswith("commit ") and re.fullmatch(r"commit [0-9a-f]+", line):
            commit = line.split()[1]
        elif line.startswith("+++ "):
            name = re.sub(r"^b/", "", line[4:])
        elif line.startswith("+"):
            out += [(commit, name, *hit) for hit in findings_in_line(line[1:], bool(ENV_FILE.search(name)))]
    return out


def show(where, kind, name, length):
    print(f"{where}: {kind}{' in ' + name if name else ''}{f' ({length} characters)' if length else ''}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find secrets in project files. Values are never printed.")
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--history", type=int, default=0, metavar="N", help="also scan the lines added by the last N commits")
    ap.add_argument("--context", type=int, default=0, metavar="N", help="also show N lines around each finding, with the values cut out")
    a = ap.parse_args(argv)
    total = scanned = 0
    skipped, failed = [], False
    for path in a.paths:
        if not os.path.exists(path):
            print(f"not found: {path}", file=sys.stderr)
            failed = True
            continue
        files, how = files_of(path)
        for f in files:
            r = scan_file(f)
            if isinstance(r, str):
                skipped.append((f, r))
                continue
            scanned += 1
            for n, kind, name, length in r:
                total += 1
                show(f"{f}:{n}", kind, name, length)
                if a.context > 0:
                    context(f, n, a.context)
        if a.history:
            h = scan_history(path, a.history)
            if h is None:
                print(f"no Git history at {path}: history was not scanned", file=sys.stderr)
                failed = True
            for commit, name, kind, var, length in h or []:
                total += 1
                show(f"history {commit} {name}", kind, var, length)
        if how == "git":
            print(f"note: files that Git ignores under {path} were not scanned", file=sys.stderr)
    for f, why in skipped:
        print(f"not scanned: {f} ({why})", file=sys.stderr)
    print(f"{total} finding(s) in {scanned} file(s); {len(skipped)} not scanned")
    return 2 if failed else 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
