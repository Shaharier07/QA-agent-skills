#!/usr/bin/env python3
"""Check saved response headers, cookies, CORS and a token's claims. Offline: it sends nothing.

    check_http_security.py headers FILE --url URL [--sensitive] [--session-cookie NAME] [--origin-sent ORIGIN]
    check_http_security.py jwt --env VARIABLE [--max-minutes N]       (or the token on standard input)

FILE holds the raw response headers, e.g. from: curl -sS -o /dev/null -D headers.txt "$URL"
After redirects, only the last response in the file is judged.
--origin-sent is the Origin header the request carried; without it, CORS reflection cannot be judged.
Cookie values and tokens are never printed. A token is decoded, not verified: no signature is checked.

Each line starts with its class (sqa-security-scope §3). Nothing here is ever a Confirmed Vulnerability:
that needs an observed effect. Exit codes: 0 nothing to report, 1 something to report, 2 unusable input.
"""
import argparse
import base64
import binascii
import json
import os
import re
import sys
import time
from urllib.parse import urlsplit

OBS, POT = "Security Observation", "Potential Vulnerability"
SECRET_CLAIMS = re.compile(r"passw|pwd|secret|ssn|card|cvv|pin$|iban|api[_-]?key", re.I)


def parse_headers(text):
    """(status, [(lower-case name, value)]) of the last response in the text."""
    blocks = [b for b in re.split(r"\r?\n\s*\r?\n", text.strip()) if re.match(r"HTTP/[\d.]+ \d{3}", b.strip())]
    if not blocks:
        raise ValueError("no HTTP response headers in the file (the first line must be like 'HTTP/2 200')")
    lines = blocks[-1].strip().splitlines()
    status = int(lines[0].split()[1])
    return status, [(k.strip().lower(), v.strip()) for k, s, v in (l.partition(":") for l in lines[1:]) if s]


def check_headers(headers, url, sensitive=False, session_cookies=(), origin_sent=None):
    out = []
    get = lambda n: [v for k, v in headers if k == n]
    first = lambda n: (get(n) or [""])[0]
    https = urlsplit(url).scheme == "https"
    if not https:
        out.append((POT, "the page is served over http: traffic can be read and changed on the way"))
    else:
        hsts = first("strict-transport-security")
        age = re.search(r"max-age\s*=\s*\"?(\d+)", hsts, re.I)
        if not hsts:
            out.append((OBS, "Strict-Transport-Security is missing"))
        elif not age or int(age.group(1)) < 15552000:
            out.append((OBS, "Strict-Transport-Security lasts less than 180 days"))
    csp = "; ".join(get("content-security-policy"))
    html = "html" in first("content-type").lower()
    if html and not csp:
        out.append((OBS, "Content-Security-Policy is missing" + (" (report-only is present, which blocks nothing)"
                    if get("content-security-policy-report-only") else "")))
    if csp:
        rules = {d.split()[0].lower(): d.split()[1:] for d in csp.split(";") if d.split()}
        scripts = rules.get("script-src", rules.get("default-src"))
        if scripts is None:
            out.append((OBS, "Content-Security-Policy does not limit scripts"))
        else:
            strict = any(re.match(r"'(nonce-|sha(256|384|512)-)", s) for s in scripts)
            if "'unsafe-inline'" in scripts and not strict:
                out.append((OBS, "Content-Security-Policy allows inline scripts ('unsafe-inline')"))
            if "'unsafe-eval'" in scripts:
                out.append((OBS, "Content-Security-Policy allows 'unsafe-eval'"))
            if any(s in ("*", "http:", "https:", "data:") for s in scripts) and "'strict-dynamic'" not in scripts:
                out.append((OBS, "Content-Security-Policy allows scripts from any host"))
    if html and "frame-ancestors" not in csp and first("x-frame-options").upper() not in ("DENY", "SAMEORIGIN"):
        out.append((OBS, "the page can be framed by any site (no frame-ancestors, no X-Frame-Options)"))
    if first("x-content-type-options").lower() != "nosniff":
        out.append((OBS, "X-Content-Type-Options: nosniff is missing"))
    if html and not first("referrer-policy"):
        out.append((OBS, "Referrer-Policy is missing"))
    if sensitive and "no-store" not in " ".join(get("cache-control")).lower():
        out.append((OBS, "a sensitive response may be cached (no Cache-Control: no-store)"))
    for name in ("server", "x-powered-by", "x-aspnet-version", "x-aspnetmvc-version"):
        if re.search(r"\d+\.\d+", first(name)):
            out.append((OBS, f"{name} reveals a version"))
    for raw in get("set-cookie"):
        parts = [p.strip() for p in raw.split(";")]
        name = parts[0].split("=", 1)[0].strip()
        attrs = {p.split("=", 1)[0].strip().lower(): (p.split("=", 1) + [""])[1].strip().lower() for p in parts[1:] if p}
        session = name in session_cookies
        cls = POT if session else OBS
        if "secure" not in attrs and (https or session):
            out.append((cls, f"cookie {name} has no Secure flag"))
        if "httponly" not in attrs:
            out.append((cls, f"cookie {name} has no HttpOnly flag" + ("" if session else " (fine when scripts must read it)")))
        if "samesite" not in attrs:
            out.append((OBS, f"cookie {name} has no SameSite attribute"))
        elif attrs["samesite"] == "none" and "secure" not in attrs:
            out.append((OBS, f"cookie {name} is SameSite=None without Secure: browsers reject it"))
        if name.startswith("__Host-") and ("secure" not in attrs or attrs.get("path") != "/" or "domain" in attrs):
            out.append((OBS, f"cookie {name} breaks the rules of its __Host- prefix"))
    missing = [c for c in session_cookies if not any(v.split("=", 1)[0].strip() == c for v in get("set-cookie"))]
    for c in missing:
        out.append(("Not judged", f"cookie {c} is not set in this response"))
    allow, creds = first("access-control-allow-origin"), first("access-control-allow-credentials").lower() == "true"
    if allow == "*" and creds:
        out.append((OBS, "CORS allows every origin with credentials: browsers refuse it, but the intent is unsafe"))
    elif allow == "null" and creds:
        out.append((POT, "CORS trusts the origin 'null' with credentials"))
    elif origin_sent and allow == origin_sent and urlsplit(origin_sent).netloc != urlsplit(url).netloc:
        out.append((POT if creds else OBS, f"CORS accepts the origin that was sent{' with credentials' if creds else ''}: "
                    "a finding only when that origin should not be trusted"))
    elif allow and not origin_sent and allow != "*":
        out.append(("Not judged", "CORS reflection: repeat the request with an untrusted Origin header and use --origin-sent"))
    return out


def decode_part(part):
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)).decode("utf-8"))


def check_jwt(token, max_minutes=60, now=None):
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise ValueError("this is not a signed JSON Web Token (three parts)")
    try:
        head, claims = decode_part(parts[0]), decode_part(parts[1])
    except (ValueError, binascii.Error):
        raise ValueError("the token cannot be decoded")
    if not isinstance(head, dict) or not isinstance(claims, dict):
        raise ValueError("the token cannot be decoded")
    out, now = [], now or time.time()
    alg = str(head.get("alg", ""))
    if alg.lower() in ("none", "") or not parts[2]:
        out.append((POT, "the token is not signed (alg none): check whether the server accepts it"))
    exp, iat = claims.get("exp"), claims.get("iat")
    number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if not number(exp):
        out.append((POT, "the token has no expiry (exp)"))
    else:
        start = iat if number(iat) else now
        minutes = (exp - start) / 60
        if minutes > max_minutes:
            out.append((OBS, f"the token lives {minutes:.0f} minutes, more than the {max_minutes} expected"))
    for c in ("iss", "aud"):
        if c not in claims:
            out.append((OBS, f"the token has no {c} claim"))
    for c in claims:
        if SECRET_CLAIMS.search(c):
            out.append((POT, f"the claim {c!r} may hold a secret: a token's content is readable by anyone who holds it"))
    return f"alg {alg or 'missing'}; claims: {', '.join(claims) or 'none'}", out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline check of saved headers, cookies, CORS and token claims.")
    sub = ap.add_subparsers(dest="command", required=True)
    h = sub.add_parser("headers")
    h.add_argument("file")
    h.add_argument("--url", required=True)
    h.add_argument("--sensitive", action="store_true")
    h.add_argument("--session-cookie", action="append", default=[])
    h.add_argument("--origin-sent")
    j = sub.add_parser("jwt")
    j.add_argument("--env", help="the environment variable that holds the token")
    j.add_argument("--max-minutes", type=int, default=60)
    a = ap.parse_args(argv)
    try:
        if a.command == "headers":
            with open(a.file, encoding="utf-8", errors="replace") as fh:
                status, headers = parse_headers(fh.read())
            print(f"response {status}, {len(headers)} headers")
            out = check_headers(headers, a.url, a.sensitive, tuple(a.session_cookie), a.origin_sent)
        else:
            token = os.environ.get(a.env, "") if a.env else sys.stdin.read()
            if not token.strip():
                raise ValueError("no token was given")
            summary, out = check_jwt(token, a.max_minutes)
            print(summary)
    except (OSError, ValueError) as e:
        print(f"unusable input: {e}", file=sys.stderr)
        return 2
    for cls, text in out:
        print(f"{cls}: {text}")
    found = [c for c, _ in out if c in (OBS, POT)]
    print(f"{len(found)} to report")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
