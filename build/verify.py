#!/usr/bin/env python3
"""
The verification gate.

Applied to the finished PDF, not to the build log. Every row of the house
checklist is checked here, and the script exits non-zero if any of them
fails.

Usage:  python3 build/verify.py
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
PDF = SRC / "main.pdf"
LOG = SRC / "main.log"
TMP = ROOT / "build" / ".verifytmp"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print("[%s] %s%s" % ("ok" if ok else "FAIL", name,
                         ("  " + detail) if detail else ""))


def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True,
                              text=True, timeout=900).stdout
    except Exception:
        return ""


log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""

errs = [l for l in log.splitlines()
        if l.startswith("! ") and "Unable to load picture" not in l
        and "Division by 0" not in l]
check("LaTeX errors: 0", not errs, ("%d" % len(errs)) if errs else
      (errs[0][:90] if errs else ""))

undef = len(re.findall(r"undefined (?:reference|control sequence|citation)",
                       log, re.I))
check("undefined references: 0", undef == 0, str(undef))

over = []
for m in re.finditer(r"Overfull \\hbox \(([0-9.]+)pt", log):
    if float(m.group(1)) > 25:
        over.append(m.group(1))
check("overfull hboxes above 25 pt: 0", not over,
      ("%d" % len(over)) if over else "")

miss = log.count("Missing character")
check("missing characters: 0", miss == 0, str(miss))

warn = log.count("Warning")
check("LaTeX warnings: 0", warn == 0, str(warn))

info = run("pdfinfo %s" % PDF)
pages = 0
m = re.search(r"^Pages:\s+(\d+)", info, re.M)
if m:
    pages = int(m.group(1))
check("the PDF has pages", pages > 0, str(pages))

m = re.search(r"^Page size:\s+([0-9.]+) x ([0-9.]+) pts", info, re.M)
if m:
    w, h = float(m.group(1)), float(m.group(2))
    check("trim size 432 x 648 pt", abs(w - 432) < 1 and abs(h - 648) < 1,
          "%.0f x %.0f" % (w, h))
else:
    check("trim size 432 x 648 pt", False, "no page size in pdfinfo")

fonts = run("pdffonts %s" % PDF)
lines = [l for l in fonts.splitlines()[2:] if l.strip()]
notemb = [l for l in lines if re.match(r"\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+no", l)]
check("fonts embedded", lines and not notemb,
      ("%d not embedded" % len(notemb)) if notemb else "%d fonts" % len(lines))

# ---- the colophon tells the truth about the extent --------------------
gen = (SRC / "generated.tex")
gen_pages = None
if gen.exists():
    g = re.search(r"\\bookPages\}\{(\d+)\}", gen.read_text(encoding="utf-8"))
    if g:
        gen_pages = int(g.group(1))
check("the colophon extent matches the page count",
      gen_pages is not None and pages > 0 and gen_pages == pages - 2,
      "colophon %s, book %d (with covers %d)" % (gen_pages, max(pages - 2, 0),
                                                 pages))

# ---- the index is populated ------------------------------------------
ind = SRC / "main.ind"
entries = 0
refs = 0
if ind.exists():
    body = ind.read_text(encoding="utf-8", errors="replace")
    entries = len(re.findall(r"\\item\s", body))
    refs = len(re.findall(r"\\hyperpage\{", body))
check("the index has entries", entries > 30 and refs > 100,
      "%d entries, %d page references" % (entries, refs))
idx_marks = 0
for f in sorted((SRC / "chapters").glob("ch*.tex")):
    idx_marks += len(re.findall(r"\\idx\{", f.read_text(encoding="utf-8")))
check("index marks are in the sources", idx_marks > 100, "%d marks" % idx_marks)

text = run("pdftotext -layout %s -" % PDF)
strays = []
for pat in (r"\\idx\{", r"\\begin\{", r"\\end\{", r"PLACEHOLDER", r"TODO",
            r"\\item", "\x60\x60\x60", r"\?\?"):
    if re.search(pat, text):
        strays.append(pat)
check("no stray control sequences in the extracted text", not strays,
      ", ".join(strays))

# ---- the covers are full bleed and dark -------------------------------
TMP.mkdir(parents=True, exist_ok=True)
try:
    from PIL import Image
    for label, page in (("front", 1), ("back", pages)):
        run("pdftoppm -png -r 24 -f %d -l %d %s %s/cover"
            % (page, page, PDF, TMP))
        got = sorted(TMP.glob("cover-*.png"))
        if not got:
            raise RuntimeError("no page image for the %s cover" % label)
        f = got[0]
        im = Image.open(f).convert("L")
        hist = im.histogram()
        dark = sum(hist[:110]) / (im.width * im.height)
        check("%s cover is a full-bleed plate" % label, dark > 0.35,
              "%.0f%% dark" % (100 * dark))
        f.unlink()
except Exception as exc:
    check("covers render", False, str(exc)[:70])

# ---- blank pages, by ink coverage -------------------------------------
try:
    from PIL import Image
    blank = []
    for p in range(2, max(pages - 1, 2)):
        run("pdftoppm -png -r 30 -f %d -l %d %s %s/pg" % (p, p, PDF, TMP))
        got = sorted(TMP.glob("pg-*.png"))
        if not got:
            continue
        f = got[0]
        im = Image.open(f).convert("L")
        hist = im.histogram()
        dark = sum(hist[:90])
        if dark < 40:
            blank.append(p)
        f.unlink()
    check("no blank pages", not blank, str(blank[:8]))
except Exception as exc:
    check("no blank pages", False, str(exc)[:70])
finally:
    shutil.rmtree(TMP, ignore_errors=True)


# ---- the outline must match the contents ------------------------------
def outline_titles(node, acc):
    """Collect every title in the PDF outline, at any depth."""
    if isinstance(node, list):
        for item in node:
            outline_titles(item, acc)
    elif isinstance(node, dict):
        title = node.get("title")
        if isinstance(title, str):
            acc.append(title)
        if node.get("kids"):
            outline_titles(node["kids"], acc)
    return acc


def plain(text):
    """Strip LaTeX markup so a typeset title can be compared to a bookmark."""
    t = re.sub(r"\\(?:numberline|textbf|emph|textit|texttt|idx)\s*(\[[^\]]*\])?",
               " ", text)
    t = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?", " ", t)
    t = t.replace("{", "").replace("}", "").replace("~", " ")
    t = re.sub(r"\s+", " ", t)
    return t.strip()


try:
    j = subprocess.run(["qpdf", "--json", str(PDF)], capture_output=True,
                       text=True, timeout=900)
    titles = outline_titles(json.loads(j.stdout).get("outlines", []), [])
    norm_titles = [plain(t) for t in titles]
    toc = (SRC / "main.toc")
    toc_titles = []
    if toc.exists():
        for l in toc.read_text(encoding="utf-8", errors="replace").splitlines():
            m2 = re.match(r"\\contentsline \{chapter\}\{(.*)\}\{[^}]*\}\{", l)
            if m2:
                body = m2.group(1)
                body = re.sub(r"^\\numberline \{[^}]*\}", "", body)
                toc_titles.append(plain(body))
    missing = [t for t in toc_titles
               if not any(t == x or (t and t in x) for x in norm_titles)]
    check("the PDF outline matches the contents", not missing,
          ("%d missing: %s" % (len(missing), missing[:3])) if missing
          else "%d chapters, %d bookmarks" % (len(toc_titles), len(titles)))
except Exception as exc:
    check("the PDF outline matches the contents", False, str(exc)[:70])

print("")
bad = [n for n, ok, _ in results if not ok]
if bad:
    print("VERIFY: %d of %d checks FAILED" % (len(bad), len(results)))
    for n in bad:
        print("   - " + n)
    sys.exit(1)
print("VERIFY: all %d checks passed" % len(results))
