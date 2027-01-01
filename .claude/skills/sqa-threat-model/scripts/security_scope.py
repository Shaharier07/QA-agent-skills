#!/usr/bin/env python3
"""Scope gate for security testing (sqa-security-scope §1). Default: deny.

It reads the scope the user authorised and answers one question: may this check run
against this URL? It sends nothing to any host.

    security_scope.py init                                       write an empty scope file (nothing authorised)
    security_scope.py validate                                   check the scope file
    security_scope.py list                                       show what is authorised
    security_scope.py check --url URL --category C [--attempts N] [--agent NAME]

Common option: --file PATH (default artifacts/security-scope.json).
Exit codes of check: 0 allowed, 1 denied, 2 no usable scope file (also denied).
Every decision is appended to <scope file>.log without the path or query of the URL,
because those can hold tokens.

Scope file:
{
  "authorised_by": "who", "authorised_on": "2027-01-01", "valid_until": "2027-01-15",
  "quote": "the user's own words",
  "targets": [{
    "host": "staging.example.test", "environment": "staging",
    "categories": ["passive", "access-control"],
    "paths": ["/"],                      optional, default: every path
    "excluded_paths": ["/billing"],      optional
    "max_login_attempts": 3,             optional, needed for check --attempts
    "restricted_authorisation": "...",   the user's words, needed for active-scan and fuzzing
    "production_authorisation": "..."    the user's words, needed when environment is production
  }],
  "never": ["payments.example.test"]     hosts that are refused even when a target lists them
}
"""
import argparse
import datetime
import json
import os
import posixpath
import re
import sys
from urllib.parse import unquote, urlsplit

DEFAULT = os.path.join("artifacts", "security-scope.json")
CATEGORIES = ("passive", "access-control", "authentication", "session", "input-probe", "request-forgery",
              "file-upload", "api", "business-logic", "mobile")
RESTRICTED = ("active-scan", "fuzzing")
FORBIDDEN = ("destructive-exploitation", "denial-of-service", "load", "brute-force", "credential-theft",
             "data-extraction", "third-party", "social-engineering", "persistence")
ENVIRONMENTS = ("local", "development", "test", "staging", "production")
NOT_A_PERSON = re.compile(r"^(s?qa-.*|claude.*|ai|agent|assistant|system|bot|ci|script|.*-(agent|engineer|architect|coordinator))$", re.I)
PORTS = {"http": 80, "https": 443, "ws": 80, "wss": 443}


class ScopeError(Exception):
    pass


def parse_day(value, field):
    try:
        return datetime.date.fromisoformat(str(value))
    except ValueError:
        raise ScopeError(f"{field} must be a date such as 2027-01-15")


def split_host(text):
    """'host' or 'host:port' -> (host, port or None)."""
    m = re.fullmatch(r"(\[[0-9a-fA-F:]+\]|[A-Za-z0-9._-]+)(?::(\d{1,5}))?", text)
    if not m:
        raise ScopeError(f"host {text!r} must be one exact host name, with an optional port (no wildcard, range or URL)")
    return m.group(1).strip("[]").lower().rstrip("."), int(m.group(2)) if m.group(2) else None


def validate(scope):
    if not isinstance(scope, dict):
        raise ScopeError("the scope must be a JSON object")
    for field in ("authorised_by", "quote"):
        if not str(scope.get(field) or "").strip():
            raise ScopeError(f"{field} is empty: nothing is authorised")
    if NOT_A_PERSON.match(str(scope["authorised_by"]).strip()):
        raise ScopeError(f"authorised_by {scope['authorised_by']!r} is an agent or a script: only the user can authorise security testing")
    start = parse_day(scope.get("authorised_on"), "authorised_on")
    end = parse_day(scope.get("valid_until"), "valid_until")
    if end < start:
        raise ScopeError("valid_until is before authorised_on")
    targets = scope.get("targets")
    if not isinstance(targets, list) or not targets:
        raise ScopeError("targets is empty: nothing is authorised")
    for t in targets:
        if not isinstance(t, dict):
            raise ScopeError("every target must be an object")
        host = str(t.get("host") or "")
        split_host(host)
        if t.get("environment") not in ENVIRONMENTS:
            raise ScopeError(f"{host}: environment must be one of {', '.join(ENVIRONMENTS)}")
        cats = t.get("categories")
        if not isinstance(cats, list) or not cats:
            raise ScopeError(f"{host}: no categories")
        for c in cats:
            if c in FORBIDDEN:
                raise ScopeError(f"{host}: {c} is never allowed (sqa-security-scope §2)")
            if c not in CATEGORIES + RESTRICTED:
                raise ScopeError(f"{host}: unknown category {c!r}")
            if c in RESTRICTED and not str(t.get("restricted_authorisation") or "").strip():
                raise ScopeError(f"{host}: {c} needs restricted_authorisation with the user's words")
        if t["environment"] == "production" and not str(t.get("production_authorisation") or "").strip():
            raise ScopeError(f"{host}: production needs production_authorisation with the user's words")
        for field in ("paths", "excluded_paths"):
            value = t.get(field, [])
            if not isinstance(value, list) or not all(isinstance(p, str) and p.startswith("/") for p in value):
                raise ScopeError(f"{host}: {field} must be a list of paths that start with /")
        if t.get("paths") == []:
            raise ScopeError(f"{host}: paths is empty; leave it out to allow every path")
        n = t.get("max_login_attempts", 0)
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            raise ScopeError(f"{host}: max_login_attempts must be a whole number")
    never = scope.get("never", [])
    if not isinstance(never, list):
        raise ScopeError("never must be a list of hosts")
    for h in never:
        split_host(str(h))
    return scope


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return validate(json.load(fh))
    except FileNotFoundError:
        raise ScopeError(f"{path} does not exist: nothing is authorised")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ScopeError(f"{path} cannot be read: {e}")


def clean_path(path):
    """Decode until stable and resolve '..', so an encoded path cannot slip past a path rule."""
    for _ in range(5):
        decoded = unquote(path)
        if decoded == path:
            break
        path = decoded
    return posixpath.normpath("/" + path.replace("\\", "/").split(";", 1)[0].lstrip("/"))


def under(path, prefix):
    prefix = clean_path(prefix)
    return prefix == "/" or path == prefix or path.startswith(prefix + "/")


def decide(scope, url, category, attempts=None, today=None):
    """(allowed, reason)"""
    today = today or datetime.date.today()
    if category in FORBIDDEN:
        return False, f"{category} is never allowed (sqa-security-scope §2)"
    if category not in CATEGORIES + RESTRICTED:
        return False, f"unknown category {category}"
    if today > parse_day(scope["valid_until"], "valid_until"):
        return False, f"the authorisation ended on {scope['valid_until']}"
    if today < parse_day(scope["authorised_on"], "authorised_on"):
        return False, f"the authorisation starts on {scope['authorised_on']}"
    try:
        parts = urlsplit(url)
        host, port = (parts.hostname or "").rstrip("."), parts.port
    except ValueError:
        return False, "the URL is not valid"
    if parts.scheme not in PORTS or not host:
        return False, "the URL needs http, https, ws or wss and a host"
    if parts.username is not None or "\\" in url or re.search(r"\s", url):
        return False, "the URL holds a user name, a backslash or a space: write it plainly"
    default = PORTS[parts.scheme]
    port = port or default
    for h in scope.get("never", []):
        nh, np = split_host(h)
        if nh == host and np in (None, port):
            return False, f"{host} is on the never list"
    path, reason = clean_path(parts.path or "/"), f"{host}:{port} is not in the authorised targets"
    matching = [t for t in scope["targets"] if split_host(t["host"]) in ((host, port), (host, None) if port == default else None)]
    if any(under(path, p) for t in matching for p in t.get("excluded_paths", [])):
        return False, "the path is excluded from the scope"
    for t in matching:
        if not any(under(path, p) for p in t.get("paths", ["/"])):
            reason = "the path is outside the authorised paths"
            continue
        if category not in t["categories"]:
            reason = f"{category} is not authorised for {t['host']} (authorised: {', '.join(t['categories'])})"
            continue
        if attempts is not None and attempts > t.get("max_login_attempts", 0):
            reason = f"{attempts} attempts are more than the {t.get('max_login_attempts', 0)} authorised"
            continue
        return True, f"{category} is authorised for {t['host']} ({t['environment']}) until {scope['valid_until']}"
    return False, reason


def log(path, url, category, agent, allowed, reason):
    try:
        host = urlsplit(url).hostname or "?"
    except ValueError:
        host = "?"
    row = {"time": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "agent": agent or "",
           "host": host, "category": category, "decision": "allowed" if allowed else "denied", "reason": reason}
    try:
        with open(path + ".log", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError as e:
        print(f"note: the decision could not be logged: {e}", file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scope gate for security testing. Default: deny.")
    ap.add_argument("command", choices=("init", "validate", "list", "check"))
    ap.add_argument("--file", default=DEFAULT)
    ap.add_argument("--url")
    ap.add_argument("--category")
    ap.add_argument("--attempts", type=int)
    ap.add_argument("--agent")
    a = ap.parse_args(argv)
    if a.command == "init":
        os.makedirs(os.path.dirname(a.file) or ".", exist_ok=True)
        empty = {"authorised_by": "", "authorised_on": "", "valid_until": "", "quote": "", "targets": [], "never": []}
        try:
            with open(a.file, "x", encoding="utf-8") as fh:
                json.dump(empty, fh, indent=2)
                fh.write("\n")
        except FileExistsError:
            print(f"{a.file} exists and was left as it is")
            return 0
        print(f"wrote {a.file}: nothing is authorised yet")
        return 0
    if a.command == "check" and (not a.url or not a.category):
        ap.error("check needs --url and --category")
    try:
        scope = load(a.file)
    except ScopeError as e:
        print(f"DENIED: no usable scope. {e}")
        if a.command == "check" and os.path.isdir(os.path.dirname(a.file) or "."):
            log(a.file, a.url, a.category, a.agent, False, "no usable scope file")
        return 2
    if a.command == "validate":
        print(f"valid: {len(scope['targets'])} target(s), until {scope['valid_until']}")
        return 0
    if a.command == "list":
        print(f"Authorised by {scope['authorised_by']} on {scope['authorised_on']}, until {scope['valid_until']}")
        for t in scope["targets"]:
            print(f"- {t['host']} ({t['environment']}): {', '.join(t['categories'])}; "
                  f"sign-in attempts: {t.get('max_login_attempts', 0)}; excluded: {', '.join(t.get('excluded_paths', [])) or 'none'}")
        missing = [c for c in CATEGORIES if not any(c in t["categories"] for t in scope["targets"])]
        print("Not authorised anywhere: " + (", ".join(missing) or "none"))
        return 0
    allowed, reason = decide(scope, a.url, a.category, a.attempts)
    log(a.file, a.url, a.category, a.agent, allowed, reason)
    print(("ALLOWED: " if allowed else "DENIED: ") + reason)
    return 0 if allowed else 1


if __name__ == "__main__":
    sys.exit(main())
