# The AI Business Case

**Cost, Return, and the Decision to Build**

DOI: [10.5281/zenodo.25840844](https://doi.org/10.5281/zenodo.25840844)

Status as of 31 December 2026: **research phase**. The evidence base is being assembled through a structured deep-research run; the manuscript has not been drafted. The research report will live in `research/ (including deep_research_2026-12-31.md, the evidence base)`.

## What this book is for

The book answers one question for the people who have to sign for AI spending: is the money worth it, and how would you know? It is written for executives, finance teams, boards and the engineering leaders who answer to them. It treats the AI business case as a decision under uncertainty, not a technology showcase.

It is planned as a brochure-and-handbook in one: a clean, executive-grade design, photorealistic plates of executive offices, boardrooms and meeting spaces, tables, figures, and runnable code examples that measure AI impact inside a real business.

The working argument: the difference AI makes is measurable, but rarely measured; the discipline of measuring it (unit costs, cost per successful outcome, a baseline, attribution, payback) is the missing capability, and it is teachable.

## Repository layout

- `source/` — LaTeX sources. Standing identity lives in `source/identity.tex`; the DOI is defined there once.
- `research/` — the deep-research report, source ledger, research log and corrections.
- `figures/` — computed figures, plates, cover art and code output.
- `build/` — build helpers, figure generators, index and verification scripts.
- `output/` — built PDF.
- `BUILD_NOTES.md` — the build pipeline and design decisions.
- `ZENODO_METADATA.md` — deposit metadata and the intake-form copy.

## House conventions

- Built with XeLaTeX through `build.sh`; the book is assembled from `source/main.tex`.
- Title, subtitle, author, imprint, edition, licence, DOI and repository URL are declared once in `source/identity.tex` and read everywhere.
- Commits use the house identity `Gerald Enrique Nelson Mc Kenzie <editorial@ticointernet.example>`.
- Covers are generated from `figures/` plates through the house cover script; no text is baked into photographic plates.
- Every derived number and every claim must trace to the research ledger; conflicts are recorded in `research/corrections.md`, not hidden.
- Code examples used in the book are runnable and tested; their outputs are generated, not hand-typed.

## Licence

Apache License 2.0. See `LICENSE`.

## Publisher

Tico Internet LLC.
