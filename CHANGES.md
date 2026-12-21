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
- Follow-up after the first Overleaf build: Figure 1 and Table 1 now come after the first paragraph of the introduction.
  Placed before it, they left a gap between the abstract and the PVLDB blocks on page 1.

## Final method: direct time leaves, subspace Multi-Stitch with HOSVD start (2026-12-18)
- Method (Sections 4-6): every block of a new time leaf is decomposed directly by Tucker-ALS (no STITCH along query
  modes); STITCH along time and the query Multi-Stitch run in the span of the blocks' factors (Algorithm 3, now
  "SubMultiStitch") and start from a HOSVD computed in that span (new Lemma 6.2); a query runs one sweep; queries
  that restrict no mode split the longest complete hits up to a budget of B = 16 blocks (Algorithm 1). Algorithm 2
  rewritten. Exactness theorem stated for the same start (e.g. the same HOSVD start).
- Analysis (Section 7): leaf term rD^{p-1} -> rD^{p-1} log^q(2D) in Theorems 7.3 and 7.4 and Table 1; new
  Proposition 7.2 (query time with subspace Multi-Stitch: the terms in L, M, D carry r^2); Lemma 6.4 covers the HOSVD
  start; nested time-factor expansion tightened to O(2^h r^2); note on explicit time factors (implementation);
  operation counts recomputed for the new design (amortized 3.7-26x the bound, worst case 4.3-74x; subspace/usual
  median 75% amortized, 1.8% worst case; no setting more expensive).
- Experiments (Section 8): new results data/real/q1v2_*.json and subms_*.json; Table 5 (build: new design vs.
  static nodes by STITCH) and Table 6 (queries, incl. "Ours faster") regenerated, Figure 1 from the new width set.
  MD-TUCKET is more accurate than TUCKET-cut in 120/120 random queries (median excess 1.4-2.0% vs 4.3-14.8%), in
  398/398 width queries with M < 64 and in 77/80 full-width queries; faster in 102/120 random queries (1.4-2.7x on
  average). Tucker-ALS remains the most accurate in every query. Build 1.11-1.23x faster than stitching static nodes
  with subspace STITCH; the slowest insert is 1.5-2.2x faster than with the usual STITCH but 0.77-1.17x of subspace
  STITCH with nested factors (explicit time factors), stated in the text. Remark that the subspace/HOSVD techniques
  also apply to TUCKET's query; the baseline uses TUCKET's published algorithm.
- Timing: MD-TUCKET and TUCKET-cut fastest of three alternating rounds; Tucker-ALS timed once in the earlier run of
  the same queries on the same machine (stated in Metrics).
- Abstract, introduction (approach, contributions, Table 1), related work and conclusion updated and shortened to keep
  the body within 12 pages (Libertine test build: references start on page 12).

## Insert table, batched build, Algorithm 3 consistency (2026-12-19)
- Insert latency vs. baselines (new Table 5, replaces the build table): MD-TUCKET vs. TUCKET (the structure TUCKET-cut answers
  from), measured in the same run (data/real/q1v3_*.json): mean / p99 / max per insert and total. TUCKET timed as published
  (Tucker-ALS of the slice, usual STITCH) and "fast" (truncated SVD of the slice, subspace STITCH). Tucker-ALS maintains
  nothing. Section 8.3 states the result honestly: MD-TUCKET inserts are 4.4-7.1x slower than published TUCKET on average
  (8.3-11.3x than fast TUCKET) because every time node holds 127 decompositions instead of one; per maintained
  decomposition they are 17-28x cheaper; break-even against Tucker-ALS at one query per 31-313 inserts. Finding (ii) and the
  conclusion mention the insert price.
- Build implementation (same decompositions): a one-step block is a matrix, so its Tucker-ALS is the truncated SVD,
  computed directly; all combinations of one static level are processed by one batched SVD / batched subspace STITCH.
  Verified against the previous build: stored blocks agree to <= 4.9e-11, query errors to <= 8.3e-9. Inserts became
  4.8-9.8x faster than the unbatched build. Queries (Table 6, Figure 1) now come from this run; latencies of MD-TUCKET and
  TUCKET-cut were re-measured (both somewhat slower on the machine than in the previous run): 120/120 more accurate, faster
  in 101/120, 1.3-2.7x on average; 297-612x faster than Tucker-ALS on the three larger data sets.
- Algorithm 3 made consistent with the text and proofs: mode-level rule that keeps the original coordinates if a mode would
  have fewer than rho_n coordinates (used by the remark after Theorem 6.3; now also implemented instead of an assertion);
  sweeps in order of decreasing length (the HOSVD start covers every mode but the longest); explicit stopping test on the fit
  ||G||^2 / sum_b ||H_b||^2 with tolerance tau, after at most S sweeps (Theorem 6.3: "stop after the same sweep");
  Lemma 6.2: E_b places coordinates, not rows. Settings: STITCH along time S = 2, queries S = 1.

## Algorithm 3 vs. proofs, second check (2026-12-19, v7.1)
- Section 6.1: a single-block segment's thin QR "can be taken as" Q = V_b, F = I (Algorithm 3 computes a QR there).
- Algorithm 3 input: factors with orthonormal columns (needed for ||B~||^2 = sum_b ||H_b||^2 and for the QR coordinates).
- Theorem 6.3: both versions also use the same stopping rule; the case rho_n = l_n cites the guard (line 8, now labelled).
- Lemma 6.4: "the time mode adds nothing" holds with nested time factors; added a proof that line 8 never applies to STITCH
  (the two inputs' widths add up to at least the result's width, since rho_n = min(u_n, prod_{m != n} u_m)); checked
  numerically on 200,000 random shapes and ranks.
- Moved Tables 4-6 earlier in the source so they share page 11, and shortened some sentences; the body ends on page 12
  in the Libertine test build.

## Algorithm 3 vs. proofs, third check (2026-12-19, v7.2)
- Update order: Theorem 6.3 now requires both versions to update the modes in the same order (Algorithm 3: decreasing length).
- Stopping rule: Algorithm 3 takes the stopping rule and its normalizer N as input. STITCH as in TUCKET (Section 2):
  |f_s - f_{s-1}| < tau with N the squared data norm; MD-TUCKET: |f_s - f_{s-1}| < tau (1 - f_s) with N = sum_b ||H_b||^2.
  Theorem 6.3 requires the same rule and N; the fit ||G||^2 / N is then equal in both versions. Section 2: the HOOI fit is
  ||G||^2 / ||X||^2 (squared, as implemented).
- Nested time factors: a single-block segment now always uses the block's own factor as its basis (Algorithm 3, line 2),
  so along time Q_1 = diag(U_L, U_R) with identity coordinates also when a child's width equals its length (before, such a
  segment kept its original coordinates, and the stored small matrix would not have been a transfer matrix). The guard of
  line 10 never replaces these bases for STITCH (Lemma 6.4). Same rule in mdq.py; answers unchanged (<= 7.3e-14).

## v8: selective materialization, query planner, new baselines, (L, M) grid (2026-12-21)
Based on the cloud copy of v7.2: the linked computer was not reachable, so changes made to the repository after v7.2
are not included. Compare before overwriting.

### Method (Sections 4-5)
- Selective materialization (new Section 4.3): the block of time node w (level h) and combination u of segment-tree nodes
  is stored only if 2^h |u| >= V (V = 256); threshold level h_u = max(0, ceil(log2(V/|u|))). The raw slices are kept, and
  smaller blocks are decomposed from them when a query needs them. Figure 3 shows the stored blocks for V = 8.
- Deamortized insert (Algorithm 2): a threshold block is decomposed from the raw slices by a truncated HOSVD (Gram
  matrices); blocks above it are built by batched subspace STITCH along time (HOSVD start, one sweep). Tasks are grouped
  into chunks of at most 2V cells in a FIFO queue, and every insert runs at most K = 3 chunks.
- Query planner (Algorithm 1): partial pieces along query modes with theta = 0.7 (as TUCKET's partial hits along time);
  adjacent all-raw rows and columns of the block grid are merged, so the blocks still form a grid; a cost model chooses
  between the direct plan (randomized HOSVD of the box, one power step, then one HOOI update per mode) and the stitch plan
  (raw rectangles by the same randomized HOSVD, then subspace Multi-Stitch with the HOSVD start and one sweep).
- Not implemented: a query that arrives while a block is still queued would use the children of its time node or the raw
  data. The text describes this; the experiments run queries after the inserts, as TUCKET's evaluation does.

### Analysis (Section 7)
- N_V = sum_u min(1, |u|/V) <= min{(2D-1)^q, (D(ceil(log D)+1))^q / V} decompositions per insert (N_V = 7/4 for q = 1,
  D = 64, V = 256).
- Proposition 7.1 (Multi-Stitch), Theorem 7.2 (query: log T + log L log^q M + min of the direct plan and the stitch plan;
  the raw-data term rVD^{p-1-q} log^q(2M) does not grow with L), Theorem 7.3 (insert, amortized and worst case with K
  chunks per insert), Corollary 7.4 (TUCKET with subspace STITCH), Proposition 7.5 (space: TD^{p-1} raw numbers plus at
  most 2TN_V decompositions). Validation paragraph: 3.2-3.5 builds per insert measured, against 254 for the full structure.
- Table 1: rows for D-Tucker and Zoom-Tucker; Table 2 adds V and theta.

### Experiments (Section 8, rewritten)
- Baselines: TUCKET-cut; Zoom-Tucker-cut (blocks of T/(2 ceil(log2 T)) = 315/92/91/125 steps, Tucker-ALS per block, QR trim,
  TUCKET's stitching); D-Tucker-cut (rank-10 SVDs of the slices of the two largest modes, extraction, D-Tucker's
  initialization and iterations; equal to HOOI on the extracted compressed box up to 3e-13); Tucker-ALS timed with TUCKET's
  settings, converged Tucker-ALS (tol 1e-6, <= 200 sweeps) as the accuracy reference.
- Workload: L in {16, 32, ...} up to about T/2, M in {2, ..., 64}, 20 random queries per cell, 3600 queries; every method
  answers every query 3 times in a random order of the methods (median kept); bootstrap 95% CIs; medians of the relative
  error, because the reference error is below 1e-4 on 200 AirQuality boxes.
- New Figure 4 (latency and error against L, CI bands), Table 3 (summary per data set), Figure 5 (every (L, M) cell:
  ratio to the best baseline), Table 4 (inserts and space), Table 5 (threshold V); Figure 1 is now computed from the grid
  (color = method, as in Figure 4; marker = data set).
- Results: mean latency 1.81-2.84 ms vs 3.60-6.42 (TUCKET-cut), 3.74-6.63 (Zoom-Tucker-cut), 4.63-11.0 (D-Tucker-cut),
  33.6-376 ms (Tucker-ALS); faster than each baseline in 80-96% of the queries, fastest in 143 of 180 cells and at every L.
  Median relative error 0.6-2.0% vs 27.2-104% (TUCKET-cut), 30.2-153% (Zoom-Tucker-cut), 1.48-192% (D-Tucker-cut); lowest
  median error in 122 of 180 cells. Inserts 0.443-2.66 ms, 1.2-2.4x faster than published TUCKET; slowest insert
  19.9-26.6 ms vs 45.8-114 ms. Planner: 25-29% lower latency and median error 0.9-2.1% -> 0.4-1.4% (canonical pieces);
  partial pieces another 16-24% lower latency for +0.2-0.6 points of error. V = 256 -> 1024: 1.8-2.2x less insert work, 1.6-3.3x less
  space, +8-23% latency.
- Stated honestly in the text: converged Tucker-ALS is the most accurate method in all but one query; D-Tucker-cut is
  more accurate from L = 128-512 on (Traffic, USStock, KRStock), at up to 110-117 ms per query; TUCKET with the truncated
  SVD of the slice and subspace STITCH inserts faster than MD-TUCKET on Traffic, USStock and KRStock; MD-TUCKET stores
  2.5-6.3x TUCKET's space plus 24-125 MB of raw data (102-184 MB with nested time factors).
- Removed: the data set table (shapes are in the text), the table of TUCKET on full streams and the planner table (both
  as text), and the old q1 tables and figures (data/real/q1v3_*.json is no longer used).

### Text and layout
- Abstract, introduction (Table 1, nomenclature, contributions), related work (D-Tucker, randomized HOSVD, persistent
  sketches, DS-FD) and conclusion rewritten; refs: jang2023dtuckero, minster2020randomized, shi2021persistent, yin2024dsfd.
- Length checked with the template's own fonts (libertine, newtxmath, microtype with font expansion, as on Overleaf with
  pdfLaTeX): the body ends on page 12 and the references start at the bottom of page 12. No overfull lines.
- The ambiguous "exceeds that of Tucker-ALS by x%, that of TUCKET-cut by y%" is now "x% above Tucker-ALS, against y% for
  TUCKET-cut" (abstract, finding (ii), contributions).
