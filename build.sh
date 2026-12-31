#!/bin/sh
# Build "The AI Business Case" to PDF.
# Usage: ./build.sh
set +e
cd "$(dirname "$0")"
SRC=source
OUT=output
mkdir -p "$OUT"
. build/fonts_env.sh

# 1. the covers are two separate documents; the main book includes them as
#    its first and last leaves.
sh build/make_covers.sh >/dev/null || echo "WARNING: make_covers.sh failed"

# 2. index marks: one per term per chapter, placed by the script.
python3 build/add_index.py >/dev/null || echo "WARNING: add_index.py failed"

# 3. word count from the book's own source text.
python3 - <<'PY'
import re, pathlib
src = pathlib.Path("source")
files = (sorted(src.glob("chapters/*.tex")) + sorted(src.glob("appendices/*.tex"))
         + [src/"frontmatter.tex", src/"backmatter.tex"])
words = 0
for f in files:
    t = f.read_text(encoding="utf-8")
    # A listing is quoted source, not prose: the block is removed before the
    # count so that the colophon's word count remains a count of the writing.
    t = re.sub(r"\\begin\{codeblock\}.*?\\end\{codeblock\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{outblock\}.*?\\end\{outblock\}", " ", t, flags=re.S)
    t = re.sub(r"\\(begin|end)\{[^}]*\}(\[[^\]]*\])?", " ", t)
    t = re.sub(r"\\[a-zA-Z@]+\\*?(\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}$^_&~\\]", " ", t)
    t = re.sub(r"\s+", " ", t)
    words += len([w for w in t.split() if re.search(r"[A-Za-z0-9]", w)])
pathlib.Path("source/generated.tex").write_text(
    "\\newcommand{\\bookPages}{0}\n"
    "\\newcommand{\\bookWords}{0}\n", encoding="utf-8")
print("body word count:", words)
pathlib.Path("source/.wordcount").write_text(str(words), encoding="utf-8")
PY

# 4. figures: every figure is computed by build/make_figures.py.
python3 build/make_figures.py >/dev/null || echo "WARNING: make_figures.py failed"

# 5. typeset
cd "$SRC"
# -file-line-error names the file and the line of every error, which is the
# only practical way to find a malformed table among many chapters.
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null || true
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null
if [ -f main.aux ]; then makeindex -q main.idx 2>/dev/null || true; fi
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null

# 6. page count, then refresh the colophon.
# The count has to converge: injecting it changes the colophon, which can
# repaginate the book, which changes the count. The loop stops when the
# number stops moving and fails loudly if it will not settle.
WORDS=$(cat .wordcount)
PAGES=""
for attempt in 1 2 3 4 5; do
  TOTAL=$(pdfinfo main.pdf | awk '/^Pages:/{print $2}')
  WANT=$((TOTAL - 2))      # exclude the front and back cover leaves
  if [ "$PAGES" = "$WANT" ]; then
    break
  fi
  PAGES=$WANT
  python3 - "$PAGES" "$WORDS" <<'PY'
import sys, pathlib
pages, words = sys.argv[1], int(sys.argv[2])
formatted = f"{words:,}"
pathlib.Path("generated.tex").write_text(
    "\\newcommand{\\bookPages}{" + pages + "}\n"
    "\\newcommand{\\bookWords}{" + formatted + "}\n", encoding="utf-8")
PY
  xelatex -interaction=nonstopmode main.tex >/dev/null
  xelatex -interaction=nonstopmode main.tex >/dev/null
done
TOTAL=$(pdfinfo main.pdf | awk '/^Pages:/{print $2}')
FINAL=$((TOTAL - 2))
if [ "$FINAL" != "$PAGES" ]; then
  echo "ERROR: the page count did not settle (colophon says $PAGES, book has $FINAL)"
  exit 1
fi
cd ..
cp "$SRC/main.pdf" "$OUT/The-AI-Business-Case.pdf"
echo "PAGES=$PAGES (of $TOTAL including covers)  WORDS=$WORDS"
pdfinfo "$OUT/The-AI-Business-Case.pdf" | head -12

# 7. the verification gate, applied to the finished PDF.
python3 build/verify.py
