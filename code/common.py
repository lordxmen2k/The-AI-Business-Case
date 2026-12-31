"""Shared helpers for the workbook. Standard library only."""

import csv
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data"


def load_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def read_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def money(value, places=2):
    return "$" + format(value, ",.%df" % places)

def pct(value, places=1):
    return format(100.0 * value, ".%df" % places) + "%"


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def normal_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def percentile(xs, q):
    ys = sorted(xs)
    if not ys:
        return 0.0
    k = (len(ys) - 1) * q
    lo = int(math.floor(k))
    hi = int(math.ceil(k))
    if lo == hi:
        return ys[lo]
    return ys[lo] + (ys[hi] - ys[lo]) * (k - lo)


def rule(char="-", width=64):
    return char * width


def table(headers, rows, aligns=None):
    """Plain fixed-width table; prints as monospace text."""
    cols = len(headers)
    aligns = aligns or ["l"] + ["r"] * (cols - 1)
    data = [[str(c) for c in headers]] + [[str(c) for c in row] for row in rows]
    widths = [max(len(row[i]) for row in data) for i in range(cols)]
    out = []
    for n, row in enumerate(data):
        cells = []
        for i, cell in enumerate(row):
            if aligns[i] == "l":
                cells.append(cell.ljust(widths[i]))
            else:
                cells.append(cell.rjust(widths[i]))
        out.append("  ".join(cells).rstrip())
        if n == 0:
            out.append("  ".join("-" * widths[i] for i in range(cols)))
    return "\n".join(out)
