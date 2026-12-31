#!/usr/bin/env python3
"""Insert index marks into the book sources.

One mark per term per file: the first occurrence of the term in each chapter
getting an index mark immediately after it. The script is idempotent: every
mark it has placed is removed before any is placed, so a mark can never end
up nested inside another one.

Marks are not placed inside a label, a caption, a heading, a cross-reference,
a file path, an inline code argument or inline mathematics, because those are
written to an auxiliary file, typeset in another font, or expanded again on
read-back.

Usage:  python3 build/add_index.py
"""
import glob
import os
import re

TERMS = [
    ("Attribution", r"\battribution\b"),
    ("Baseline", r"\bbaseline\b"),
    ("Board paper", r"board paper"),
    ("Bootstrap", r"\bbootstrap\b"),
    ("Build or buy", r"build or buy|build, buy"),
    ("Cached input", r"cached input|prefix cach"),
    ("Cost per successful outcome", r"cost per successful outcome|cost per outcome"),
    ("Counterfactual", r"counterfactual"),
    ("Difference-in-differences", r"difference-in-differences"),
    ("Discount rate", r"discount rate"),
    ("DORA", r"\bDORA\b"),
    ("Evidence ladder", r"evidence ladder|ladder"),
    ("Gartner", r"\bGartner\b"),
    ("Haircut", r"\bhaircut\b"),
    ("Holdout", r"\bholdout\b"),
    ("Hurdle rate", r"\bhurdle\b"),
    ("IKEA", r"\bIKEA\b"),
    ("Invoice query", r"invoice query"),
    ("Klarna", r"\bKlarna\b"),
    ("Ledger", r"\bledgers?\b"),
    ("Learning curve", r"learning curves?"),
    ("Minimum detectable effect", r"minimum detectable effect|\bMDE\b"),
    ("MIT NANDA", r"\bNANDA\b"),
    ("Net present value", r"net present value|\bNPV\b"),
    ("OpenTelemetry", r"OpenTelemetry"),
    ("Payback", r"\bpayback\b"),
    ("Pilot", r"\bpilot\b"),
    ("Pre-trend", r"pre-trend"),
    ("Productivity", r"\bproductivity\b"),
    ("Realisation factor", r"realisation factor"),
    ("Review capacity", r"review capacity"),
    ("ROI", r"\bROI\b"),
    ("Sensitivity", r"\bsensitivity\b"),
    ("Six gates", r"six gates"),
    ("Spend watch", r"spend watch"),
    ("Stop clause", r"stop clause"),
    ("Synthetic data", r"\bsynthetic\b"),
    ("Throughput", r"\bthroughput\b"),
    ("Token", r"\btokens?\b"),
    ("Tokenomics", r"Tokenomics"),
    ("Unit economics", r"[Uu]nit economics"),
    ("Vendor", r"\bvendor\b"),
]

BLOCKED = re.compile(
    r"\\(label|caption|ref|eqref|pageref|cite|src|file|code|path|texttt|chapter|"
    r"section|subsection|subsubsection|part|title|item|thd|includegraphics)"
    r"(\[[^\]]*\])?\{")
MARK = re.compile(r"\\idx\{[^{}]*\}")
MATH = re.compile(r"\$[^$]*\$")
VERB_START = re.compile(r"\\begin\{(codeblock|outblock|verbatim|lstlisting|listing|transcript)\}")
VERB_END = re.compile(r"\\end\{(codeblock|outblock|verbatim|lstlisting|listing|transcript)\}")


def bounded(pattern):
    """Wrap each alternative in word boundaries unless it already has them."""
    out = []
    for part in pattern.split("|"):
        if part.startswith("\\b") or part.endswith("\\b"):
            out.append(part)
        elif part.startswith("\\") and part.endswith("\\"):
            out.append(part)
        else:
            out.append(r"\b%s\b" % part)
    return "|".join(out)


def strip_marks(text):
    previous = None
    while previous != text:
        previous = text
        text = MARK.sub("", text)
    return text


def blocked_spans(line):
    """Character ranges where a mark must not go."""
    spans = []
    for m in BLOCKED.finditer(line):
        i = m.end()
        depth = 1
        while i < len(line) and depth:
            if line[i] == "{":
                depth += 1
            elif line[i] == "}":
                depth -= 1
            i += 1
        spans.append((m.start(), i))
    for m in MATH.finditer(line):
        spans.append((m.start(), m.end()))
    for m in MARK.finditer(line):
        spans.append((m.start(), m.end()))
    return spans


def collect():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return sorted(glob.glob(os.path.join(root, "source", "chapters", "ch*.tex")))


def main():
    files = collect()
    total = 0
    for path in files:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
        text = strip_marks(text)
        lines = text.split("\n")
        verbatim = []
        inside = False
        for line in lines:
            if inside:
                if VERB_END.search(line):
                    inside = False
                verbatim.append(True)
                continue
            if VERB_START.search(line):
                inside = True
                verbatim.append(True)
                continue
            verbatim.append(False)
        spans = [None if verbatim[n] or lines[n].lstrip().startswith("%")
                 else blocked_spans(lines[n]) for n in range(len(lines))]
        placed_here = 0
        for entry, pattern in TERMS:
            placed = False
            rx = re.compile(bounded(pattern))
            for n, line in enumerate(lines):
                if placed or spans[n] is None:
                    continue
                blocked = spans[n]
                for match in rx.finditer(line):
                    if any(a <= match.start() < b or a < match.end() <= b
                           for a, b in blocked):
                        continue
                    lines[n] = (line[:match.end()] + "\\idx{" + entry + "}"
                                + line[match.end():])
                    spans[n] = blocked_spans(lines[n])
                    placed = True
                    placed_here += 1
                    break
        total += placed_here
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        print("%-22s %2d marks" % (os.path.basename(path), placed_here))
    print("TOTAL %d marks across %d files" % (total, len(files)))


if __name__ == "__main__":
    main()
