# Multi-Dimensional Range Queries of Tucker Decomposition over Tensor Time Series

LaTeX source of the MD-TUCKET paper (PVLDB submission). It uses the official PVLDB Vol. 20 template
(<https://github.com/vldbproceedings/VLDB-Template>): `acmart.cls` (v2.19), `pvldb.sty` and
`ACM-Reference-Format.bst` are copied from that template unchanged.

## Compile

- **Overleaf**: Compiler = pdfLaTeX, Main document = `main.tex`.
- **Locally**: `latexmk -pdf main.tex`. This needs a full TeX Live or MacTeX. The template's fonts come from
  the `libertine`, `newtx` and `inconsolata` packages. Without them acmart falls back to Computer Modern,
  and the PDF will not look like the template.

## Files

| Path | Content |
|---|---|
| `main.tex` | Preamble (the template's VLDB block is unchanged), title, abstract, section order |
| `sec/*.tex` | Sections |
| `sec/gen_*.tex` | Tables, figures and numbers generated from `data/`; do not edit by hand |
| `refs.bib` | Bibliography |
| `data/` | Experiment results (JSON) that the tables and numbers come from; `data/grid/grid_*.json` holds the (L, M) grid queries, inserts and space, `data/grid/vabl_*.json` the threshold study |
| `tools/make_tables.py` | Regenerates `sec/gen_*.tex` from `data/`: `python3 tools/make_tables.py` |
| `CHANGES.md` | Revision log |

## Before submission

- Replace the placeholder authors in `main.tex` (PVLDB reviewing is single-blind).
- Set `\vldbavailabilityurl` to the public archival repository of the artifacts.
