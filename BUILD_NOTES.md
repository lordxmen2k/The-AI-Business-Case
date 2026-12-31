# Build notes — The AI Business Case

## Status

Research phase. The build pipeline and book design are specified here so the manuscript can be produced consistently once the research report is complete.

## Pipeline (to be implemented with the manuscript)

- XeLaTeX, driven by `build.sh`; source assembly in `source/main.tex`.
- Identity in `source/identity.tex` only: title, subtitle, author, imprint, edition, licence, DOI, facts date.
- `build/verify.py` runs structural checks: page count, word count, unresolved references, citation-to-ledger match, figure existence, code-output freshness.
- `build/add_index.py` builds the index once the manuscript stabilizes.
- `build/make_figures.py` draws numbered figures from data files; no hand-placed numbers.
- Covers via `build/make_covers.sh` and the cover source files; photographic plates are generated separately and held in `figures/`.

## Design brief

- Executive-grade, clean, brochure-and-handbook in one. Restrained palette, generous margins, one accent colour, no academic decoration.
- Photorealistic plates: cover, executive offices, boardrooms, meeting spaces - the places where AI spending is decided. No text baked into photographs; all typography is vector overlay.
- Tables and figures carry the numbers; prose carries the argument.
- Code listings are verified runner scripts with real output, kept short enough for an executive reader and complete enough for an analyst to re-run.

## Traps to remember from the house pipeline

- Do not put `\par` inside a `titlesec` argument; it repaginates the book.
- Do not use `\shade[top color=..., bottom color=...]` expecting transparency; use banded fills and wrap them in `\begingroup...\endgroup` so opacity does not leak.
- Do not stretch landscape plates full-bleed on a portrait page; crop to fill by height and centre.
- Zero-padded page numbers from `pdftoppm` are `hdr4-004.png`, not `hdr4-04.png`.
