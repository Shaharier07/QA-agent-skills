#!/usr/bin/env python3
"""Registry of the entities QA creates, kept in a local env file (sqa-test-data-preservation §3).

It never touches the application under test. It records what was created, protects it, and
refuses to call an entity deletable without a recorded human approval.

    init                                        check the file before creating any test data
    add TYPE FIELD=VALUE ... [--generate PASSWORD] [--secret FIELD]
    confirm NAME ID=... --read-back TEXT        the entity was read back from the application
    set NAME FIELD=VALUE ... [--reason TEXT]    a changed value keeps its old one as FIELD_PREV_n
    list [filters] [--reusable] [--json]        look here before creating a new entity
    get NAME FIELD [--reveal]
    reserve / free NAME ... --for WHO
    pass / fail NAME ... [--scenario TC] [--defect ID] [--reason TEXT]
    link NAME ... --defect ID                   connect preserved data to a defect
    release NAME ... --reason TEXT [--defect ID]
    summary NAME ... | --defect ID              reproduction data summary (Markdown)
    request-delete / approve / reject / check-delete / deleted
    verify [--execution ID]                     nothing lost, everything readable
    leaks PATH ...                              registered credentials found in reports or evidence

Exit codes: 0 done, 1 refused or problems found, 2 wrong input or the registry is not usable.
Standard library only, Python 3.8+.
"""
import argparse
import contextlib
import datetime
import json
import os
import pathlib
import re
import secrets
import stat
import string
import subprocess
import sys
import tempfile
import time

DEFAULT_NAME = ".env.test-data.local"
STATUSES = ("CREATED", "ACTIVE", "FAILED_TEST_DATA", "PRESERVED_FOR_REPRODUCTION", "PENDING_APPROVAL_FOR_DELETION",
            "APPROVED_FOR_DELETION", "DELETED_WITH_AUDIT")
CREATED, ACTIVE, FAILED, PRESERVED, PENDING, APPROVED, DELETED = STATUSES
REQUIRED = ("ENVIRONMENT", "SCENARIO", "EXECUTION_ID", "CREATED_AT", "STATUS")
OWNED = {"STATUS", "CREATED_AT", "UPDATED_AT", "LAST_RESULT", "DEFECT_ID", "DEFECTS_RESOLVED", "RESERVED_FOR", "USED_IN",
         "PRESERVATION_REASON", "VERIFIED", "ENV_SHARED"}  # changed only by their own command
VAR = re.compile(r"^\s*(?:export\s+)?(QA_([A-Z][A-Z0-9_]*?)_(\d{3,})_([A-Z][A-Z0-9_]*))\s*=(.*)$")
NAME = re.compile(r"^QA_[A-Z][A-Z0-9_]*?_\d{3,}$")
SECRET = re.compile(r"(^|_)(PASSWORD|PASSWD|PWD|PASSCODE|PIN|OTP|SECRET|TOKEN|JWT|COOKIE|CREDENTIALS?|APIKEY|"
                    r"(API|PRIVATE|ACCESS|ENCRYPTION|SIGNING)_KEY)(_|$)")
NOT_A_PERSON = re.compile(r"^(s?qa-.*|claude.*|ai|agent|assistant|auto.*|system|bot|ci|script|.*-(agent|engineer|architect|analyzer|coordinator))$", re.I)


class Refused(Exception):
    """The request breaks the retention rules."""


class Unusable(Exception):
    """Wrong input, or the registry cannot be used safely."""


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_secret(field):
    return bool(SECRET.search(field))


def split(value):
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def quote(value):
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise Unusable("a value holds a line break or control character: store it in a file and register the file's path")
    if re.fullmatch(r"[A-Za-z0-9_@%+=:,./-]*", value):
        return value
    if "'" not in value:
        return f"'{value}'"
    return '"' + re.sub(r'([\\"$`])', r"\\\1", value) + '"'


def unquote(raw):
    raw = raw.strip()
    if raw.startswith("'"):
        end = raw.find("'", 1)
        if end < 0:
            raise ValueError("unclosed quote")
        return raw[1:end]
    if raw.startswith('"'):
        m = re.match(r'"((?:[^"\\]|\\.)*)"', raw)
        if not m:
            raise ValueError("unclosed quote")
        return re.sub(r'\\([\\"$`])', r"\1", m.group(1))
    return re.split(r"\s+#", raw, maxsplit=1)[0].strip()


def git(folder, *args):
    try:
        return subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return None


class Registry:
    def __init__(self, path, audit=None):
        self.path = pathlib.Path(os.path.realpath(path))
        if self.path.name == ".env":
            raise Unusable("the project's .env is never used as the registry: use .env.test-data.local")
        self.audit_path = pathlib.Path(audit) if audit else self.path.parent / "artifacts/test-data/audit-log.jsonl"
        self.lines, self.data, self.where, self.broken = [], {}, {}, []
        self.pending = []

    # ------------------------------------------------------------ storage
    @contextlib.contextmanager
    def locked(self, timeout=30):
        """One writer at a time, across processes."""
        lock = self.path.with_name(self.path.name + ".lock")
        try:
            handle = open(lock, "a+")
            os.chmod(lock, 0o600)
        except OSError as e:
            raise Unusable(f"the registry folder is not writable ({e}). STOP: create no test data until this is fixed")
        with handle:
            try:
                import fcntl

                def take():
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except ImportError:  # Windows
                import msvcrt

                def take():
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            end = time.monotonic() + timeout
            while True:
                try:
                    take()
                    break
                except OSError:
                    if time.monotonic() > end:
                        raise Unusable("another process holds the registry lock. STOP: create no test data until it is free")
                    time.sleep(0.02)
            yield  # closing the file releases the lock

    def load(self):
        self.lines, self.data, self.where, self.broken = [], {}, {}, []
        if not self.path.exists():
            return self
        try:
            self.lines = self.path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as e:
            raise Unusable(f"the registry cannot be read ({e}). STOP: create no test data until this is fixed")
        for i, line in enumerate(self.lines):
            m = VAR.match(line)
            if not m:
                continue
            var, kind, number, field, raw = m.groups()
            if var in self.where:
                self.broken.append(f"{var} appears twice (lines {self.where[var] + 1} and {i + 1})")
                continue
            try:
                self.data.setdefault(f"QA_{kind}_{number}", {})[field] = unquote(raw)
            except ValueError as e:
                self.broken.append(f"line {i + 1}: {var}: {e}")
            self.where[var] = i
        return self

    def put(self, name, field, value):
        """Change one line, or add it to the end of its entity's block. Every other line stays as it is."""
        var, text = f"{name}_{field}", f"{name}_{field}={quote(value)}"
        if var in self.where:
            self.lines[self.where[var]] = text
        else:
            mine = [i for v, i in self.where.items() if v.startswith(name + "_") and VAR.match(self.lines[i]).group(1) == v]
            at = max(mine) + 1 if mine else len(self.lines)
            self.lines.insert(at, text)
            self.where = {v: i + (i >= at) for v, i in self.where.items()}
            self.where[var] = at
        self.data.setdefault(name, {})[field] = value

    def log(self, action, name, by, **detail):
        self.pending.append({"time": now(), "action": action, "entity": name, "by": by, **{k: v for k, v in detail.items() if v}})

    def save(self):
        """Audit file opened first, then one atomic replace, then a read-back of what was stored."""
        expected = {n: dict(f) for n, f in self.data.items()}
        try:
            self.audit_path.parent.mkdir(parents=True, exist_ok=True)
            audit = open(self.audit_path, "a", encoding="utf-8")
        except OSError as e:
            raise Unusable(f"the audit log cannot be written ({e}). Nothing was changed")
        with audit:
            tmp = None
            try:
                fd, tmp = tempfile.mkstemp(prefix=self.path.name + ".tmp-", dir=self.path.parent)  # created with mode 600
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write("\n".join(self.lines).rstrip("\n") + "\n")
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp, self.path)
            except OSError as e:
                if tmp and os.path.exists(tmp):
                    os.unlink(tmp)
                raise Unusable(f"the registry cannot be written ({e}). STOP: create no test data until this is fixed")
            for entry in self.pending:
                audit.write(json.dumps(entry, ensure_ascii=False) + "\n")
            audit.flush()
            os.fsync(audit.fileno())
        self.pending = []
        if self.load().data != expected:
            raise Unusable("the stored values do not read back as written: check the registry before going on")

    def audit_entries(self):
        if not self.audit_path.exists():
            return []
        out = []
        for line in self.audit_path.read_text(encoding="utf-8").splitlines():
            with contextlib.suppress(ValueError):
                out.append(json.loads(line))
        return out

    # ------------------------------------------------------------ safety of the file
    def file_problems(self, fix=False):
        """Not tracked by git, ignored by git, readable only by its owner."""
        problems, folder = [], self.path.parent
        inside = git(folder, "rev-parse", "--is-inside-work-tree")
        if inside is not None and inside.returncode == 0:
            if git(folder, "ls-files", "--error-unmatch", self.path.name).returncode == 0:
                problems.append(f"{self.path.name} is tracked by git: remove it from the index (git rm --cached), then retry")
            probes = (self.path.name, self.path.name + ".tmp-x")

            def exposed():
                return any(git(folder, "check-ignore", "-q", "--no-index", p).returncode != 0 for p in probes)
            if exposed() and fix:
                target = folder / ".gitignore"
                old = target.read_text(encoding="utf-8") if target.exists() else ""
                with open(target, "a", encoding="utf-8") as f:
                    f.write(("" if not old or old.endswith("\n") else "\n") + f"{self.path.name}*\n")
            if exposed():
                problems.append(f"{self.path.name} is not ignored by git: add '{self.path.name}*' to .gitignore")
        if self.path.exists() and os.name == "posix":
            if stat.S_IMODE(self.path.stat().st_mode) & 0o077:
                if fix:
                    os.chmod(self.path, 0o600)
                else:
                    problems.append(f"{self.path.name} can be read by other users: chmod 600")
        return problems

    # ------------------------------------------------------------ entities
    def entity(self, name):
        if name not in self.data:
            raise Unusable(f"{name} is not registered")
        return self.data[name]

    def secret_values(self):
        return {v: f"{n}_{f}" for n, e in self.data.items() for f, v in e.items() if is_secret(f) and len(v) >= 6}

    def no_secret_in(self, *texts):
        for text in texts:
            for value, var in self.secret_values().items():
                if text and value in text:
                    raise Refused(f"the text holds the value of {var}: name the variable instead")

    def related(self, name):
        """What this entity depends on (all levels), and what refers directly to it."""
        def refers(source):
            wanted, env = set(split(self.data[source].get("RELATED_IDS"))), self.data[source].get("ENVIRONMENT")
            return {n for n, e in self.data.items() if n != source and (n in wanted or (e.get("ID") in wanted and e.get("ENVIRONMENT") == env))}
        out, todo = set(), [name]
        while todo:
            for n in refers(todo.pop()) - out - {name}:
                out.add(n)
                todo.append(n)
        return out | {n for n in self.data if n != name and name in refers(n)}

    def referenced_by(self, name):
        me = self.data[name]
        return [n for n, e in self.data.items() if n != name and e.get("STATUS") != DELETED and not e.get("NOT_CREATED")
                and (name in split(e.get("RELATED_IDS"))
                     or (me.get("ID") and me["ID"] in split(e.get("RELATED_IDS")) and e.get("ENVIRONMENT") == me.get("ENVIRONMENT")))]

    def open_defects(self, name):
        e = self.data[name]
        return [d for d in split(e.get("DEFECT_ID")) if d not in split(e.get("DEFECTS_RESOLVED"))]

    def blockers(self, name, batch=()):
        e, out = self.entity(name), []
        if e["STATUS"] in (FAILED, PRESERVED):
            out.append(f"status is {e['STATUS']}: release it first")
        if self.open_defects(name):
            out.append(f"open defect: {', '.join(self.open_defects(name))}")
        if e.get("RESERVED_FOR"):
            out.append(f"in use by {e['RESERVED_FOR']}")
        users = [n for n in self.referenced_by(name) if n not in batch]
        if users:
            out.append(f"other entities depend on it: {', '.join(users)}")
        return out

    def append(self, name, field, value):
        have = split(self.data[name].get(field))
        if value and value not in have:
            self.put(name, field, ",".join(have + [value]))

    def status(self, name, new, action, by, **detail):
        old = self.entity(name).get("STATUS")
        self.put(name, "STATUS", new)
        self.put(name, "UPDATED_AT", now())
        self.log(action, name, by, **{"from": old, "to": new, **detail})

    def preserve(self, name, reason, by, action="fail"):
        """FAILED_TEST_DATA, then PRESERVED_FOR_REPRODUCTION, both in the audit log."""
        if self.data[name]["STATUS"] == DELETED or self.data[name].get("NOT_CREATED"):
            return False
        if self.data[name]["STATUS"] != PRESERVED:
            self.status(name, FAILED, action, by, reason=reason)
            self.status(name, PRESERVED, "preserve", by, reason=reason)
        if not self.data[name].get("PRESERVATION_REASON"):
            self.put(name, "PRESERVATION_REASON", reason)
        return True


# ---------------------------------------------------------------- input helpers
def pairs(items, allow_secret=False):
    out = {}
    for item in items:
        field, eq, value = item.partition("=")
        if not eq or not re.fullmatch(r"[A-Z][A-Z0-9_]*", field):
            raise Unusable(f"expected FIELD=VALUE with an upper-case field, got '{item.split('=')[0]}'")
        if is_secret(field) and not allow_secret:
            raise Refused(f"{field} is a credential: it would show in the terminal log. Use --generate {field}, or --secret {field} with the value on standard input")
        if field in OWNED:
            raise Refused(f"{field} is changed by its own command, not by hand")
        if re.search(r"_PREV_\d+$", field):
            raise Refused(f"{field}: previous values are kept by the tool")
        out[field] = value
    return out


def new_password(length=20):
    pools = (string.ascii_uppercase, string.ascii_lowercase, string.digits, "@%+-_=")
    chars = [secrets.choice(p) for p in pools] + [secrets.choice("".join(pools)) for _ in range(length - len(pools))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def credentials(args):
    out = {f: new_password() for f in args.generate}
    if args.secret:
        given = sys.stdin.read().splitlines()
        if len(given) != len(args.secret) or not all(given):
            raise Unusable(f"--secret needs one line on standard input per field ({len(args.secret)}), got {len(given)}")
        out.update(zip(args.secret, given))
    for f in out:
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", f) or not is_secret(f):
            raise Unusable(f"{f} is not a credential field name (e.g. PASSWORD, ACCESS_TOKEN, API_KEY)")
    return out


def visible(name, entity):
    fields = {f: v for f, v in entity.items() if not is_secret(f)}
    return fields, [f"{name}_{f}" for f in entity if is_secret(f)]


def table(rows, head):
    cells = [head] + [[str(c or "-").replace("|", "\\|") for c in r] for r in rows]
    return "\n".join(["| " + " | ".join(r) + " |" for r in cells[:1]] + ["|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in cells[1:]])


# ---------------------------------------------------------------- commands
def cmd_init(reg, a):
    problems = reg.file_problems(fix=True)
    if problems:
        raise Unusable("; ".join(problems))
    if not reg.path.exists():
        reg.lines = ["# ==================================", "# QA TEST DATA REGISTRY", "# Local only: never commit, never delete entries.",
                     "# Written by test_data_registry.py (sqa-test-data-preservation §3)", "# =================================="]
    reg.save()
    problems = reg.file_problems(fix=True) + reg.broken
    if problems:
        raise Unusable("; ".join(problems))
    print(f"READY {reg.path} · entities: {len(reg.data)} · audit log: {reg.audit_path}")


def cmd_add(reg, a):
    kind = a.type.upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*", kind) or re.search(r"_\d{3,}(_|$)", kind):
        raise Unusable("TYPE is upper-case words, e.g. TEST_USER, ORDER, UPLOADED_DOCUMENT")
    if not reg.path.exists():
        raise Unusable("the registry does not exist yet: run 'init' first. STOP: create no test data without it")
    problems = reg.file_problems(fix=True) + reg.broken
    if problems:
        raise Unusable("; ".join(problems) + ". STOP: create no test data until this is fixed")
    fields = pairs(a.fields)
    missing = [f for f in ("ENVIRONMENT", "SCENARIO", "EXECUTION_ID") if not fields.get(f)]
    if missing:
        raise Unusable(f"missing {', '.join(missing)}")
    reg.no_secret_in(*fields.values())
    for n, e in reg.data.items():
        if n.startswith(f"QA_{kind}_") and NAME.match(n) and e.get("ENVIRONMENT") == fields["ENVIRONMENT"] and e.get("STATUS") != DELETED \
                and not e.get("NOT_CREATED"):
            same = [f for f in ("ID", "EMAIL", "USERNAME") if fields.get(f) and fields[f] == e.get(f)]
            if same:
                raise Refused(f"already registered as {n} (same {', '.join(same)}): reuse it, or use other values")
    secret = credentials(a)
    used = [int(m.group(1)) for n in reg.data for m in [re.fullmatch(rf"QA_{kind}_(\d+)", n)] if m]
    name = f"QA_{kind}_{max(used, default=0) + 1:03d}"
    if reg.lines and reg.lines[-1].strip():
        reg.lines.append("")
    for f, v in {**{k: fields.pop(k) for k in ("ID", "EMAIL", "USERNAME") if k in fields}, **secret, **fields,
                 "CREATED_AT": now(), "STATUS": CREATED}.items():
        reg.put(name, f, v)
    reg.log("add", name, a.by, to=CREATED, fields=sorted(reg.data[name]))
    reg.save()
    print(f"{name} registered with status {CREATED}" + "".join(f"\n  credential: ${name}_{f}" for f in secret))
    print(f"next: create it in the application, then: confirm {name} ID=<its real ID> --read-back <how it was read back>")


def cmd_confirm(reg, a):
    e = reg.entity(a.name)
    if e["STATUS"] not in (CREATED, ACTIVE):
        raise Refused(f"{a.name} is {e['STATUS']}")
    fields = pairs(a.fields)
    reg.no_secret_in(a.read_back, *fields.values())
    for f, v in fields.items():
        if e.get(f) and e[f] != v:
            raise Refused(f"{a.name}_{f} already holds another value: use 'set' with --reason")
        reg.put(a.name, f, v)
    if not reg.data[a.name].get("ID"):
        raise Refused("no ID: read the real ID from the application (or the unique value that finds the entity)")
    twin = [n for n, o in reg.data.items() if n != a.name and n.rsplit("_", 1)[0] == a.name.rsplit("_", 1)[0]
            and o.get("ID") == reg.data[a.name]["ID"] and o.get("ENVIRONMENT") == e.get("ENVIRONMENT")]
    if twin:
        raise Refused(f"ID {reg.data[a.name]['ID']} is already registered as {twin[0]}")
    reg.put(a.name, "VERIFIED", a.read_back)
    reg.status(a.name, ACTIVE, "confirm", a.by, read_back=a.read_back)
    reg.save()
    print(f"{a.name} {ACTIVE} · ID {reg.data[a.name]['ID']}")


def cmd_set(reg, a):
    e, fields = reg.entity(a.name), pairs(a.fields)
    reg.no_secret_in(a.reason, *fields.values())
    fields.update(credentials(a))
    if not fields:
        raise Unusable("nothing to set")
    if fields.get("NOT_CREATED") and e.get("ID"):
        raise Refused("the entity has an ID, so it was created")
    changed = [f for f, v in fields.items() if e.get(f) and e[f] != v]
    if changed and not a.reason:
        raise Refused(f"{', '.join(changed)} already set: check the real value in the application, then repeat with --reason")
    for f, v in fields.items():
        if f in changed:
            n = 1 + max([int(x.rsplit("_", 1)[1]) for x in e if re.fullmatch(rf"{f}_PREV_\d+", x)], default=0)
            reg.put(a.name, f"{f}_PREV_{n}", e[f])
        reg.put(a.name, f, v)
    reg.put(a.name, "UPDATED_AT", now())
    reg.log("set", a.name, a.by, fields=sorted(fields), changed=changed, reason=a.reason)
    reg.save()
    print(f"{a.name} updated: {', '.join(fields)}" + (f" · previous value kept for {', '.join(changed)}" if changed else ""))


def cmd_list(reg, a):
    rows = []
    for name, e in reg.data.items():
        want = {"ENVIRONMENT": a.environment, "STATUS": a.status, "ROLE": a.role, "EXECUTION_ID": a.execution}
        if any(v and e.get(f, "").lower() != v.lower() for f, v in want.items()) or (a.type and not re.fullmatch(rf"QA_{a.type.upper()}_\d+", name)) \
                or (a.defect and a.defect not in split(e.get("DEFECT_ID"))) \
                or (a.scenario and a.scenario not in split(e.get("SCENARIO")) + split(e.get("USED_IN"))) \
                or (a.reusable and (e.get("STATUS") != ACTIVE or e.get("RESERVED_FOR") or reg.open_defects(name))):
            continue
        rows.append((name, e))
    if a.json:
        print(json.dumps([{"name": n, **visible(n, e)[0], "credentials": visible(n, e)[1]} for n, e in rows], indent=2, ensure_ascii=False))
    elif rows:
        print(table([[n, e.get("ID"), e.get("ROLE"), e.get("ENVIRONMENT"), e.get("STATUS"), e.get("SCENARIO"), e.get("RESERVED_FOR"), e.get("DEFECT_ID")]
                     for n, e in rows], ["Registry name", "ID", "Role", "Environment", "Status", "Scenario", "Reserved for", "Defect"]))
    else:
        print("no matching entity")


def cmd_get(reg, a):
    e = reg.entity(a.name)
    if a.field not in e:
        raise Unusable(f"{a.name} has no {a.field}")
    if is_secret(a.field) and not a.reveal:
        raise Refused(f"{a.field} is a credential. Use ${a.name}_{a.field} by name, or add --reveal inside a command that does not print it")
    print(e[a.field])


def cmd_reserve(reg, a):
    for n in a.names:
        e = reg.entity(n)
        if e.get("RESERVED_FOR") and e["RESERVED_FOR"] != a.who:
            raise Refused(f"{n} is reserved for {e['RESERVED_FOR']}")
        if e["STATUS"] == PRESERVED and not a.read_only:
            raise Refused(f"{n} is preserved for reproduction and stays unchanged: create another entity, or use --read-only")
        if e["STATUS"] not in (ACTIVE, PRESERVED):
            raise Refused(f"{n} is {e['STATUS']}")
        reg.put(n, "RESERVED_FOR", a.who)
        reg.log("reserve", n, a.by, owner=a.who, read_only=a.read_only)
    reg.save()
    print(f"reserved for {a.who}: {', '.join(a.names)}")


def cmd_free(reg, a):
    for n in a.names:
        if reg.entity(n).get("RESERVED_FOR") not in (a.who, "", None):
            raise Refused(f"{n} is reserved for {reg.data[n]['RESERVED_FOR']}")
        reg.put(n, "RESERVED_FOR", "")
        reg.log("free", n, a.by, owner=a.who)
    reg.save()
    print(f"free: {', '.join(a.names)}")


def cmd_pass(reg, a):
    for n in a.names:
        e = reg.entity(n)
        if e["STATUS"] == CREATED:
            raise Refused(f"{n} was never read back from the application: run 'confirm' first")
        reg.put(n, "LAST_RESULT", "PASS")
        reg.put(n, "UPDATED_AT", now())
        reg.append(n, "USED_IN", a.scenario)
        reg.log("pass", n, a.by, scenario=a.scenario, status=e["STATUS"])
    reg.save()
    print("\n".join(f"{n} kept · {reg.data[n]['STATUS']}" for n in a.names))


def cmd_fail(reg, a):
    if not a.reason:
        raise Unusable("--reason is required: what failed, in one line")
    reg.no_secret_in(a.reason)
    kept = {}
    for n in a.names:
        reg.entity(n)
        for m in [n, *sorted(reg.related(n))]:
            why = a.reason if m == n else f"related to {n}: {a.reason}"
            if m not in kept and reg.preserve(m, why, a.by):
                kept[m] = why
                reg.append(m, "DEFECT_ID", a.defect)
        reg.put(n, "LAST_RESULT", "FAIL")
        reg.append(n, "USED_IN", a.scenario)
    reg.save()
    print("\n".join(f"{n} {PRESERVED}" for n in kept) or "nothing to preserve")
    if not a.defect:
        print("next: link NAME ... --defect <issue ID> once the issue has one")


def cmd_link(reg, a):
    for n in a.names:
        reg.entity(n)
        for m in [n, *sorted(reg.related(n))]:
            if reg.preserve(m, f"needed to reproduce {a.defect}", a.by, "link") or reg.data[m]["STATUS"] == DELETED:
                reg.append(m, "DEFECT_ID", a.defect)
                resolved = split(reg.data[m].get("DEFECTS_RESOLVED"))
                if a.defect in resolved:  # the defect was reopened
                    reg.put(m, "DEFECTS_RESOLVED", ",".join(d for d in resolved if d != a.defect))
                reg.log("link", m, a.by, defect=a.defect)
    reg.save()
    print("\n".join(f"{n} · {e['STATUS']} · {a.defect}" for n, e in reg.data.items() if a.defect in split(e.get("DEFECT_ID"))))


def cmd_release(reg, a):
    reg.no_secret_in(a.reason)
    for n in a.names:
        e = reg.entity(n)
        if a.defect and a.defect not in split(e.get("DEFECT_ID")):
            raise Unusable(f"{n} is not linked to {a.defect}")
        reg.append(n, "DEFECTS_RESOLVED", a.defect)
        if reg.open_defects(n):
            reg.log("release", n, a.by, defect=a.defect, reason=a.reason, still_open=reg.open_defects(n))
            print(f"{n} stays {e['STATUS']}: open defect {', '.join(reg.open_defects(n))}")
        elif e["STATUS"] in (FAILED, PRESERVED):
            reg.status(n, ACTIVE, "release", a.by, defect=a.defect, reason=a.reason)
            print(f"{n} {ACTIVE} (kept)")
        else:
            reg.log("release", n, a.by, defect=a.defect, reason=a.reason)
            print(f"{n} {e['STATUS']}")
    reg.save()


def cmd_summary(reg, a):
    names = a.names or [n for n, e in reg.data.items() if a.defect and a.defect in split(e.get("DEFECT_ID"))]
    if not names:
        raise Unusable("name the entities, or a --defect that has linked data")
    print(f"### Reproduction data{' – ' + a.defect if a.defect else ''}")
    print(table([[n, (e := reg.entity(n)).get("ID"), e.get("ENVIRONMENT"), e.get("BASE_URL"), e.get("STATUS"), e.get("SCENARIO"), e.get("EXECUTION_ID"),
                  e.get("CREATED_AT"), e.get("RELATED_IDS")] for n in names],
                ["Registry name", "ID", "Environment", "Base URL", "Status", "Scenario", "Execution", "Created", "Related"]))
    shown = {"ID", "ENVIRONMENT", "BASE_URL", "STATUS", "SCENARIO", "EXECUTION_ID", "CREATED_AT", "RELATED_IDS"}
    for n in names:
        fields, creds = visible(n, reg.data[n])
        print(f"\n**{n}**")
        print("\n".join(f"- {f}: {v}" for f, v in fields.items() if f not in shown and v))
        if creds:
            print(f"- Credentials: {', '.join('`$' + c + '`' for c in creds)} (values in the local registry only)")


def cmd_request(reg, a):
    reg.no_secret_in(a.reason)
    stop = {n: b for n in a.names for b in [reg.blockers(n, a.names)] if b}
    wrong = [n for n in a.names if reg.data[n]["STATUS"] not in (ACTIVE, CREATED, PENDING)]
    if stop or wrong:
        raise Refused("keep the data:\n" + "\n".join([f"  {n}: {'; '.join(b)}" for n, b in stop.items()]
                                                     + [f"  {n}: status is {reg.data[n]['STATUS']}" for n in wrong if n not in stop]))
    for n in a.names:
        reg.put(n, "ENV_SHARED", a.shared)
        reg.status(n, PENDING, "request-delete", a.by, reason=a.reason, shared=a.shared)
    reg.save()
    print("DELETION REQUEST: a person must approve this. Until then the data is kept.")
    print(table([[n, (e := reg.data[n]).get("ID"), e.get("ENVIRONMENT"), a.shared, e.get("SCENARIO"), e.get("DEFECT_ID"), e.get("RELATED_IDS"), a.reason]
                 for n in a.names], ["Registry name", "ID", "Environment", "Shared?", "Scenario", "Closed defects", "Related", "Why delete"]))


def cmd_approve(reg, a):
    if NOT_A_PERSON.match(a.approved_by.strip()):
        raise Refused(f"'{a.approved_by}' is not a person: agents, scripts and pipelines cannot approve a deletion")
    if len(a.statement.strip()) < 3:
        raise Refused("--statement quotes the person's approval, word for word")
    reg.no_secret_in(a.statement)
    for n in a.names:
        if reg.entity(n)["STATUS"] != PENDING:
            raise Refused(f"{n} is {reg.data[n]['STATUS']}: request the deletion first")
        if reg.blockers(n, a.names):
            raise Refused(f"{n}: {'; '.join(reg.blockers(n, a.names))}")
    for n in a.names:
        reg.status(n, APPROVED, "approve", a.by, approved_by=a.approved_by, statement=a.statement)
    reg.save()
    print(f"{APPROVED}: {', '.join(a.names)}\nnext: check-delete, right before deleting exactly these entities")


def cmd_reject(reg, a):
    for n in a.names:
        if reg.entity(n)["STATUS"] not in (PENDING, APPROVED):
            raise Refused(f"{n} is {reg.data[n]['STATUS']}")
        reg.status(n, ACTIVE if reg.data[n].get("ID") else CREATED, "reject", a.by, reason=a.reason)
    reg.save()
    print(f"kept: {', '.join(a.names)}")


def cmd_check(reg, a):
    batch = [n for n, e in reg.data.items() if e.get("STATUS") == APPROVED]
    bad = []
    for n in a.names:
        why = reg.blockers(n, batch)
        if reg.data[n]["STATUS"] != APPROVED:
            why.insert(0, f"not approved ({reg.data[n]['STATUS']})")
        if why:
            bad.append(f"  {n}: {'; '.join(why)}")
    if bad:
        raise Refused("DO NOT DELETE:\n" + "\n".join(bad))
    print("may be deleted now, and nothing else:\n" + "\n".join(f"  {n} · ID {reg.data[n].get('ID')} · {reg.data[n].get('ENVIRONMENT')}" for n in a.names))


def cmd_deleted(reg, a):
    reg.no_secret_in(a.evidence)
    for n in a.names:
        if reg.entity(n)["STATUS"] != APPROVED:
            raise Refused(f"{n} is {reg.data[n]['STATUS']}: only an approved deletion can be recorded. If it is really gone, report it as lost data")
    for n in a.names:
        reg.status(n, DELETED, "deleted", a.by, evidence=a.evidence)
    reg.save()
    print(f"{DELETED}: {', '.join(a.names)} (the registry entry stays)")


def cmd_verify(reg, a):
    if not reg.path.exists():
        raise Unusable(f"{reg.path} does not exist")
    problems = reg.file_problems() + reg.broken
    entries = reg.audit_entries()
    for n, e in reg.data.items():
        if a.execution and e.get("EXECUTION_ID") != a.execution:
            continue
        lacking = [f for f in REQUIRED if not e.get(f)]
        if lacking:
            problems.append(f"{n}: missing {', '.join(lacking)}")
        if e.get("STATUS") and e["STATUS"] not in STATUSES:
            problems.append(f"{n}: unknown status {e['STATUS']}")
        if not e.get("NOT_CREATED"):
            if not e.get("ID"):
                problems.append(f"{n}: no ID. Confirm it, or set NOT_CREATED=<why> when the application refused it")
            elif e.get("STATUS") == CREATED:
                problems.append(f"{n}: not read back from the application (confirm)")
        if e.get("STATUS") == FAILED:
            problems.append(f"{n}: failed but not marked {PRESERVED}")
        if e.get("STATUS") == PRESERVED and not e.get("PRESERVATION_REASON"):
            problems.append(f"{n}: no preservation reason")
        if e.get("STATUS") in (APPROVED, DELETED) and not any(x.get("entity") == n and x.get("action") == "approve" for x in entries):
            problems.append(f"{n}: {e['STATUS']} without an approval in the audit log")
        problems += [f"{n}: related entity {r} is not registered" for r in split(e.get("RELATED_IDS")) if NAME.match(r) and r not in reg.data]
    problems += [f"{n}: in the audit log but no longer in the registry" for n in sorted({x.get("entity") for x in entries if x.get("action") == "add"})
                 if n not in reg.data]
    if problems:
        raise Refused(f"{len(problems)} problem(s):\n" + "\n".join("  " + p for p in problems))
    count = {}
    for e in reg.data.values():
        count[e.get("STATUS")] = count.get(e.get("STATUS"), 0) + 1
    print(f"OK · {len(reg.data)} entities, all readable · " + (" · ".join(f"{s} {count[s]}" for s in STATUSES if s in count) or "empty"))


def cmd_leaks(reg, a):
    needles = [(v.encode(), var) for v, var in reg.secret_values().items()]
    own = {self_path.resolve() for self_path in (reg.path, reg.path.with_name(reg.path.name + ".lock")) if self_path.exists()}
    hits, files = [], 0
    missing = [p for p in a.paths if not pathlib.Path(p).exists()]
    if len(missing) == len(a.paths):
        raise Unusable(f"nothing to check: {', '.join(missing)} does not exist")
    for p in missing:
        print(f"skipped, does not exist: {p}")
    for root in (pathlib.Path(p) for p in a.paths if p not in missing):
        for f in [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and "node_modules" not in p.parts):
            if f.resolve() in own:
                continue
            files += 1
            blob = f.read_bytes()
            hits += [f"  {f}:{blob[:blob.find(v)].count(b'%c' % 10) + 1}: value of ${var}" for v, var in needles if v in blob]
    if hits:
        raise Refused("credentials written out (name the variable instead):\n" + "\n".join(hits))
    print(f"OK · no registered credential in {files} file(s). Text inside images is not read")


def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--file", default=os.environ.get("QA_TEST_DATA_FILE"), help=f"registry file (default: {DEFAULT_NAME} in the project root)")
    p.add_argument("--audit", default=os.environ.get("QA_TEST_DATA_AUDIT"), help="audit log (default: artifacts/test-data/audit-log.jsonl)")
    sub = p.add_subparsers(dest="command", required=True)

    def add(name, func, writes=True):
        s = sub.add_parser(name)
        s.set_defaults(func=func, writes=writes)
        s.add_argument("--by", default=os.environ.get("QA_AGENT", "unspecified"), help="agent or person doing this")
        return s

    def creds(s):
        s.add_argument("--generate", action="append", default=[], metavar="FIELD", help="create a strong value and store it")
        s.add_argument("--secret", action="append", default=[], metavar="FIELD", help="read the value from standard input")
    add("init", cmd_init)
    s = add("add", cmd_add)
    s.add_argument("type")
    s.add_argument("fields", nargs="*")
    creds(s)
    s = add("confirm", cmd_confirm)
    s.add_argument("name")
    s.add_argument("fields", nargs="*")
    s.add_argument("--read-back", required=True)
    s = add("set", cmd_set)
    s.add_argument("name")
    s.add_argument("fields", nargs="*")
    s.add_argument("--reason")
    creds(s)
    s = add("list", cmd_list, writes=False)
    for f in ("type", "environment", "status", "role", "scenario", "execution", "defect"):
        s.add_argument("--" + f)
    s.add_argument("--reusable", action="store_true")
    s.add_argument("--json", action="store_true")
    s = add("get", cmd_get, writes=False)
    s.add_argument("name")
    s.add_argument("field")
    s.add_argument("--reveal", action="store_true")
    for name, func in (("reserve", cmd_reserve), ("free", cmd_free)):
        s = add(name, func)
        s.add_argument("names", nargs="+")
        s.add_argument("--for", dest="who", required=True)
        s.add_argument("--read-only", action="store_true")
    for name, func in (("pass", cmd_pass), ("fail", cmd_fail)):
        s = add(name, func)
        s.add_argument("names", nargs="+")
        s.add_argument("--scenario")
        s.add_argument("--defect")
        s.add_argument("--reason")
    s = add("link", cmd_link)
    s.add_argument("names", nargs="+")
    s.add_argument("--defect", required=True)
    s = add("release", cmd_release)
    s.add_argument("names", nargs="+")
    s.add_argument("--defect")
    s.add_argument("--reason", required=True)
    s = add("summary", cmd_summary, writes=False)
    s.add_argument("names", nargs="*")
    s.add_argument("--defect")
    s = add("request-delete", cmd_request)
    s.add_argument("names", nargs="+")
    s.add_argument("--reason", required=True)
    s.add_argument("--shared", choices=("yes", "no", "unknown"), required=True, help="is the environment shared with others?")
    s = add("approve", cmd_approve)
    s.add_argument("names", nargs="+")
    s.add_argument("--approved-by", required=True)
    s.add_argument("--statement", required=True)
    s = add("reject", cmd_reject)
    s.add_argument("names", nargs="+")
    s.add_argument("--reason")
    s = add("check-delete", cmd_check, writes=False)
    s.add_argument("names", nargs="+")
    s = add("deleted", cmd_deleted)
    s.add_argument("names", nargs="+")
    s.add_argument("--evidence", required=True)
    s = add("verify", cmd_verify, writes=False)
    s.add_argument("--execution")
    s = add("leaks", cmd_leaks, writes=False)
    s.add_argument("paths", nargs="+")
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    try:
        path = a.file
        if not path:
            top = git(pathlib.Path.cwd(), "rev-parse", "--show-toplevel")
            path = (pathlib.Path(top.stdout.strip()) if top is not None and top.returncode == 0 else pathlib.Path.cwd()) / DEFAULT_NAME
        reg = Registry(path, a.audit)
        if a.writes:
            with reg.locked():
                a.func(reg.load(), a)
        else:
            a.func(reg.load(), a)
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 1
    except Unusable as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
