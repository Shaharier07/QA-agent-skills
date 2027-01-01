#!/usr/bin/env python3
"""CVSS 3.1 base score from a vector, by the formula of the FIRST specification.

    cvss31.py score "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N"
    cvss31.py table "<vector>"      the score plus a Markdown table with a reasoning column to fill in

Base metrics only. Temporal and environmental metrics and CVSS 4.0 are refused, not ignored.
Exit codes: 0 scored, 2 invalid vector.
"""
import math
import sys

METRICS = {
    "AV": ("Attack Vector", {"N": ("Network", 0.85), "A": ("Adjacent", 0.62), "L": ("Local", 0.55), "P": ("Physical", 0.2)}),
    "AC": ("Attack Complexity", {"L": ("Low", 0.77), "H": ("High", 0.44)}),
    "PR": ("Privileges Required", {"N": ("None", 0.85), "L": ("Low", 0.62), "H": ("High", 0.27)}),
    "UI": ("User Interaction", {"N": ("None", 0.85), "R": ("Required", 0.62)}),
    "S": ("Scope", {"U": ("Unchanged", None), "C": ("Changed", None)}),
    "C": ("Confidentiality", {"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)}),
    "I": ("Integrity", {"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)}),
    "A": ("Availability", {"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)}),
}
PR_CHANGED = {"N": 0.85, "L": 0.68, "H": 0.5}


def parse(vector):
    parts = vector.strip().split("/")
    if parts[0] != "CVSS:3.1":
        raise ValueError("the vector must start with CVSS:3.1/ (this tool does not compute other versions)")
    got = {}
    for p in parts[1:]:
        k, sep, v = p.partition(":")
        if not sep or k not in METRICS:
            raise ValueError(f"{p!r} is not a base metric (base score only)")
        if k in got:
            raise ValueError(f"{k} appears twice")
        if v not in METRICS[k][1]:
            raise ValueError(f"{k} must be one of {', '.join(METRICS[k][1])}")
        got[k] = v
    missing = [k for k in METRICS if k not in got]
    if missing:
        raise ValueError(f"missing: {', '.join(missing)}")
    return got


def roundup(x):
    """Roundup of the specification, Appendix A (integer arithmetic, no floating point surprises)."""
    n = round(x * 100000)
    return n / 100000.0 if n % 10000 == 0 else (math.floor(n / 10000) + 1) / 10.0


def base_score(vector):
    m = parse(vector)
    w = {k: METRICS[k][1][v][1] for k, v in m.items()}
    changed = m["S"] == "C"
    pr = PR_CHANGED[m["PR"]] if changed else w["PR"]
    iss = 1 - (1 - w["C"]) * (1 - w["I"]) * (1 - w["A"])
    impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15 if changed else 6.42 * iss
    exploitability = 8.22 * w["AV"] * w["AC"] * pr * w["UI"]
    if impact <= 0:
        return 0.0
    return roundup(min((1.08 if changed else 1.0) * (impact + exploitability), 10))


def severity(score):
    return ("None" if score == 0 else "Low" if score < 4 else "Medium" if score < 7 else "High" if score < 9 else "Critical")


def main(argv):
    if len(argv) != 2 or argv[0] not in ("score", "table"):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        score = base_score(argv[1])
    except ValueError as e:
        print(f"invalid vector: {e}", file=sys.stderr)
        return 2
    print(f"{score:.1f} {severity(score)} {argv[1].strip()}")
    if argv[0] == "table":
        print("\n| Metric | Value | Why |\n|---|---|---|")
        for k, v in parse(argv[1]).items():
            print(f"| {METRICS[k][0]} ({k}) | {METRICS[k][1][v][0]} | |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
