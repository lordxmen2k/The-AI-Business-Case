# Corrections — The AI Business Case

Errors and conflicts caught during research and production, kept rather than
hidden. Conflicts between sources are handled in the text at the point where
the number appears; the rows below record what was corrected and why.

## Conflicts between sources, kept open in the manuscript

| # | The conflict | Resolution in the book |
| --- | --- | --- |
| 1 | Brynjolfsson, Li and Raymond report 14 per cent in the 2023 working paper and 15 per cent in the 2025 published version, on samples of 5,179 and 5,172 [14]. | Both figures are quoted with their sample counts; the published version is cited as the result, the working paper as the earlier estimate. |
| 2 | BCG's 2025 and 2026 value categories are not comparable because the value test changed; the 2026 index reports 7.5 per cent value at scale against 5 per cent in 2025 [4] [11]. | The two years are never differenced as an improvement. The book says the definition moved. |
| 3 | METR's 2025 result (19 per cent longer on real tasks) and its 2026 replication point in different directions because of selection, and the design was changed as a result [12] [13]. | Both are reported, with the selection effect named, rather than one being quoted as the answer. |
| 4 | Gartner's 22 per cent reaching scale and 13 per cent reporting significant value describe different thresholds of the same word [5] [6]. | Each is quoted with its own question; they are not merged into a single "scale" number. |
| 5 | Microsoft Copilot estimates were corrected in later versions [16]. | The corrected figures are the ones used. |
| 6 | Accenture's China index is often quoted as 88 per cent investing against 8 per cent returning; the reported figures are 88 per cent of advanced applications beyond pilot and 14 per cent of firms reporting significant value [85]. | The report figures are used and the misquotation is named in Chapter 8. |
| 7 | The "95 per cent of AI projects fail" claim [26] [27] sits beside measured abandonment of 42 per cent and 46 per cent [31], which answer a different question. | The book quotes the 95 per cent figure with its sample (52 interviews) and places it against the abandonment measures. |

## Corrections made in production

| # | What was wrong | Fix |
| --- | --- | --- |
| 1 | The workbook's synthetic data did not reach the token share quoted in the text for the long-context contract-review workflow (the personal-assistant share in the report is about 13 per cent). | `build/make_data.py` was recalibrated (seed 20261231) so long-context contract review reaches 12.9 per cent of run cost; every printed figure was regenerated from the scripts and the prose follows the transcripts. |
| 2 | Case volumes in the worked case (45,000–50,000 a year) were not consistent with the annual cash profile printed by `tco.py`. | Volumes set to 52,000, 60,000 and 64,000 in years one to three, with baseline $9.17 and AI cost $2.14 per successful outcome; the sensitivity grid and break-evens were recomputed. |
| 3 | A path macro in a table caption broke the build: `\path` is fragile in a moving argument and fails when the caption is written to the list of tables. | Captions use `\texttt{}` with escaped underscores; the trap is recorded in `BUILD_NOTES.md`. |
| 4 | Three tables ran into the type block: a label column narrower than the word "Recommendation" (two chapters) and a six-column ledger table. | Column widths were widened or narrowed within the measure; the gate now fails on any overfull box above 25 pt. |
| 5 | Two tables in the cases chapter and Appendix B were taller than the page and were silently moved. | Each was split into two tables with the same caption stem. |

## What is not verified

- The workbook's data are synthetic by design and labelled as such on the page and in Appendix A. The figures they produce are arithmetic demonstrations, not measurements of a real firm.
- Model price tables are list prices at 31 December 2026 and will age fastest; Appendix B dates every table and says so.
- Survey findings are self-reported unless the source is an experiment or a field study, and the book labels them accordingly.
