# Proofreading and PVLDB compliance pass (2026-12-18)

## Template (PVLDB Vol. 20)
- Switched to the official template (github.com/vldbproceedings/VLDB-Template): `acmart.cls` v2.19 and `pvldb.sty`
  unchanged, `\usepackage{pvldb}` after `\documentclass`, `\vldbtopmatter` after `\maketitle` (reference format,
  license footnote, artifact block, ALL-CAPS headings). The previous draft hand-copied the Vol. 19 block.
- Added `\Description` to both figures (acmart accessibility).
- Length: references start on page 10; the limit for regular research papers is 12 pages excluding references.

## Still needed before submission
- Real author names and affiliations (PVLDB is single-blind).
- `\vldbavailabilityurl`: a public archival repository with code, data and instructions (required at submission;
  personal web pages are not accepted).
- Abstract registration by the 25th of the previous month; full paper by the 1st, 5 pm PT (last Vol. 20 deadline:
  March 1, 2027). At least one author must be a qualified reviewer; every author needs a CMT account and an ORCID
  (or DBLP / Google Scholar / Semantic Scholar) profile; declare conflicts of interest.

## Content corrections
- Theorem 1 (exactness): now assumes that the selected singular subspaces are unique, is proved on column spaces
  (rotation invariance), and is followed by a remark on ties, rank deficiency and rounding. The previous remark
  ("sign or rotation never matters") was wrong for ties at the truncation point.
- Ranks: Section 2 now distinguishes target rank r, width rho_n (number of factor columns, min(r, l_n), capped by the
  product of the other widths) and numerical rank; "actual rank" is gone. Mode lengths are l_n (n was both an index
  and a size); U_L/U_R replace U_l/U_r (clash with r).
- Removed false or unsupported statements: "almost all insert work is STITCH" (Tucker-ALS of new slices is 29-77% of
  it) and the reason attributed to TUCKET for theta. TUCKET's insert bounds are now quoted from its Proposition 6.3
  (amortized O(rD^{p-1} + r^{2p-2}(D + log T)), worst case O(rD^{p-1} + r^{2p-2}(D log T + T))); the worst cases agree
  with ours for q = 0, and our amortized bound is a factor r lower in the D term.
- STITCH and Multi-Stitch: start, stopping rule, stacking on the concatenation mode, segments; insert order of
  combinations.
- Claims (abstract, introduction, conclusion): query accuracy, query latency, TUCKET STITCH time vs total insert
  time, and MD-TUCKET slowest insert vs total build are reported separately; the synthetic "up to 93x" is no longer
  in the abstract; exactness is stated with its condition.
- Experiments: exactness reported per data set (6.5e-8 on AirQuality, at most 1.4e-13 elsewhere); accuracy discussion
  separates ranges wider than the target rank from narrower ones (where the ratio metric explodes); Tucker-ALS with
  TUCKET's settings is within 0.4% of the reference (median 0.05%) on AirQuality, Traffic and USStock.
- Related work: added database literature on synopses and approximate query processing; bibliography completed with
  verified pages and publishers.

## Open experimental issues (not changed in this pass)
- Query design: lengths should satisfy rank < length < mode size, time lengths <= T/4, full factorial cells with
  paired endpoints, random execution order, median of 3 timed runs for every method, exclusion of trivial boxes.
- Timed Tucker-ALS with TUCKET's settings in the same run as the other methods; exact box norm in the Multi-Stitch
  stopping rule; query-complexity fits; q = 2; error vs number of query modes; streaming queries; coverage-based
  cropping; storage measurements.

## Second review round (2026-12-18)
- Theorem 1: the proof now carries the right-hand orthogonal factor explicitly (Z = Q_n Z~ P^T); the degenerate case
  argues with the columns of Q_n (at least rho_n by the basis rule) instead of dim S_n, which can be smaller when the
  inputs' factor columns are dependent. The basis rule now also requires rho_n <= rho_1n + rho_2n (added to rstitch.py
  as well; it never triggered in the experiments, whose results are unchanged).
- STITCH starts from random factors (not column-orthonormal), as implemented.
- Synthetic scaling: the speedups for different D are now compared at the same T = 64 (1.05x, 1.13x, 1.66x).
- Table 4 is described as the STITCH time of the build; the Tucker-ALS of the single-index leaves (30-137 s, same for
  both versions) is stated separately.
- Speedup ranges are truncated so that they match ratios recomputed from the rounded table entries (94-154x instead of
  95-154x); the median per-query speedup (72-104x) is reported as well.
- References: pages, publishers, addresses and DOIs completed and verified against DBLP / publisher pages.

## Template check (2026-12-18)
- main.tex: the template's header comments restored verbatim; the acknowledgments block of the template added (commented
  out) before the bibliography. The class and style files were already byte-identical to the official repository.
- PDFs compiled in Claude's environment use Computer Modern because the template's fonts (libertine, newtx,
  inconsolata) are not installed there. Compile on Overleaf (pdfLaTeX) to get the template's look.
- Added README.md and .gitignore for the GitHub repository / Overleaf sync.

## Restructured after earlier PVLDB papers (2026-12-18)
Model: TUCKET (PVLDB 17(13), 2024), the paper this work extends, plus the VLDB 2027 call for papers. The call asks
algorithmic regular papers for "precise pseudocode" and allows 12 pages excluding references.
- Abstract opens with the research question, as in TUCKET.
- Figure 1 (page 1): accuracy against the width of the queried range (the former width figure, with a legend for the two
  line styles).
- Table 1 (page 2): comparison of Tucker-ALS, TUCKET, TUCKET + subspace STITCH, MD-TUCKET and MD-TUCKET + subspace STITCH
  in functionality, time per query and amortized time per insert (p, q constant; derived from Section 7 and TUCKET's
  Prop. 6.1/6.3). Table 2: nomenclature, moved to the introduction and extended.
- Introduction ends with the research question and a contributions list (Problem, Data structure, Subspace STITCH,
  Theoretical guarantees, Empirical evaluation).
- Section 3: problem statement (Problem 1) and Figure 2 (a query box and its canonical blocks).
- Section 4 "MD-TUCKET: Data Structure Design": new subsection Challenges and Key Ideas; Nested Segment Trees with
  Figure 3 (decompositions stored at one time node).
- Section 5 "MD-TUCKET: Operations": Algorithm 1 (Query with Multi-Stitch), Algorithm 2 (Append).
- Section 6: Algorithm 3 (Subspace STITCH).
- Section 7 renamed "Theoretical Analysis"; theorems named; acmart's own theorem environments (numbered within sections,
  as in TUCKET).
- Section 8 "Experimental Evaluation": summary of findings (i)-(v); Experimental Settings split into Datasets, Baselines,
  Workloads, Metrics, Implementation and environment; subsections Exactness, Efficiency of STITCH and Inserts, Accuracy and
  Latency of Queries, Scalability on Synthetic Streams.
- Section 10 renamed "Conclusion and Future Work". No result or number changed.
