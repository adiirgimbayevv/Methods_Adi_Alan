# Point-by-Point Peer Review Response Letter (Task 5 — Paper P915)

**Manuscript Title:** *LLM-Generated Feedback and Short-Term Programming Outcomes: A Cluster-Adjusted Reanalysis of ProgFeed*  
**Authors:** Adi Irgimbayev and Alan Shmyrin  
**Camera-Ready Paper:** `output/pdf/Task4_IEEE_Paper.pdf` (LaTeX source: `docs/task4_ieee.tex`, BibTeX: `docs/task4_references.bib`)  
**Public Repository:** <https://github.com/adiirgimbayevv/Methods_Adi_Alan>

We sincerely thank both anonymous reviewers (Reviewer 1 and Reviewer 2) for their thorough, constructive critiques of our earlier 6-page single-column report (`Task3_Report_ProgFeed.pdf`). Every Major and Minor comment from both reports has been carefully addressed in the revised 4-page Camera-Ready IEEE conference manuscript and accompanying reproducible codebase. Below we detail our point-by-point revisions.

---

## Response to Major Comments (Reviewer 1 & Reviewer 2)

### 1. IEEE Two-Column Conference Format, 4-Page Budget & IMRaD Structure *(R1-Major 1; R2-M1)*
- **Reviewer Critique:** The earlier submission was a 6-page single-column report (`Task 3`) lacking an Abstract, Index Terms, numbered IMRaD sections, formal mathematical equations, multi-panel figures, and an IEEE reference list, with 55–60% blank space on figure pages.
- **Action Taken:** We completely restructured the manuscript into the official two-column IEEE Conference template (`\documentclass[conference]{IEEEtran}`, `docs/task4_ieee.tex`, compiled cleanly to **exactly 4 balanced pages** in `output/pdf/Task4_IEEE_Paper.pdf`). We added a 190-word Abstract, 5 Index Terms, numbered IMRaD sections (**I. Introduction**, **II. Methodology**, **III. Results and Discussion**, **IV. Limitations, Threats to Validity, and Conclusion**), four formal numbered mathematical equations **(1)–(4)**, two multi-panel publication figures (**Fig. 2** and **Fig. 3**), an architecture pipeline diagram (**Fig. 1**), and **13 peer-reviewed IEEE references `[1]–[13]`**. All four pages are densely and cleanly balanced with zero excessive whitespace and zero overflow onto page 5.

### 2. Unifying the Contribution & Resolving Disconnection with the Local ETL Benchmark *(R1-Major 2; R2-M2)*
- **Reviewer Critique:** Combining the pedagogical ProgFeed study and an unmotivated Python-vs-pandas micro-benchmark created two disconnected studies; both reviewers recommended focusing the 4-page manuscript on one primary contribution (replacing the micro-benchmark with deeper statistical modeling of the feedback intervention) while keeping the ETL benchmark in supplementary material.
- **Action Taken:** We adopted this recommendation directly. The 4-page Camera-Ready IEEE paper is now **100% focused on the ProgFeed classroom feedback study**, replacing the disconnected micro-benchmark pages with formal pairwise hypothesis testing, cluster-robust ANCOVA regressions, Hake normalized gain, debugging efficiency (attempts & time to full credit), and per-protocol sensitivity checks. The upgraded local ETL benchmark (extended to the full 17,385 rows per `R2-M6`) is explicitly cited as supplementary repository material in Section II-A and Section III-B.

### 3. Formal Hypothesis Testing, Pairwise Between-Arm Contrasts, Effect Sizes & Cluster-Robust ANCOVA *(R1-Major 3; R2-M3)*
- **Reviewer Critique:** Only overlapping per-arm intervals were reported without formal null/alternative hypotheses, between-arm pairwise differences ($\Delta$ pp with 95% CIs and $p$-values), multiplicity adjustment, effect sizes, or regression controls for lab difficulty and baseline first-attempt score.
- **Action Taken:** We added full statistical inference to `src/analyze_progfeed.py` (exported to `data/processed/progfeed_pairwise_contrasts.csv` and `data/processed/progfeed_regression_results.csv`) and reported all findings in **Section II-C**, **Table III**, and **Fig. 2**:
  - Defined formal hypotheses in Section I (`nl` vs. no feedback as primary contrast $H_0\!: \Delta = 0$, $H_1\!: \Delta \neq 0$; `tc` vs. no feedback and `nl` vs. `tc` as Holm–Bonferroni adjusted secondary contrasts).
  - Computed **student-cluster bootstrap pairwise contrasts** ($B=5{,}000$, seed $= 42$, resampling `student_id` across the combined two-arm pool to preserve within-student crossover pairing), reporting $\Delta$, 95% CIs, raw & Holm-adjusted $p$-values, and small-sample bias-corrected **Hedges' $g$**.
  - Fitted **cluster-robust ANCOVA OLS models (Eq. 3–4, 157 student clusters)** controlling for lab fixed effects (`lab05–lab09`) and baseline first-attempt score (`first_score_pct`), proving that raw score-gain differences ($+3.96$ pp, $p=0.427$, Holm $p=0.854$) vanish once headroom is controlled ($\hat{\beta}_{\text{nl}} = -0.75$ pp, 95% CI $[-5.71, +4.22]$, $p=0.768$, $R^2=0.654$).

### 4. Outcome Definitions, Ceiling Effects, Baseline Headroom, Attempts-to-Success & Replacing Degenerate Boxplots *(R2-M4)*
- **Reviewer Critique:** Missing formal definitions of `failed`, `full credit`, and score aggregation; unshown first-attempt score distributions (headroom); ceiling effects at 90–93% causing final-score boxplots to collapse into a flat line at 100%.
- **Action Taken:**
  - Explicitly defined all outcomes and scoring formulas in **Section II-B (Eqs. 1–2)**.
  - Added baseline first-attempt score means/SDs (`30.9`, `30.4`, `25.9` pp; ANOVA $p=0.447$) and **Hake normalized gain** (`0.939`, `0.907`, `0.932`, $p=0.861$) in **Table II** and **Table III**.
  - Added **attempts to full credit** ($K_i$) and **elapsed resolution time** (minutes). Importantly, we present this finding with strict multiplicity discipline: the primary `nl` vs. no-feedback reduction ($\Delta = -0.49$ attempts, nominal $p=0.046$) does **not** survive Holm correction (**Holm $p=0.092$**), whereas only the **secondary** `nl` vs. `tc` contrast survives Holm adjustment (**$\Delta = -0.72$ attempts**, 95% CI $[-1.29, -0.18]$, raw $p=0.007$, **Holm $p=0.022$**, Hedges' $g=-0.39$), alongside lower descriptive median resolution time (**5.7 min** vs. **10.4–13.8 min**).
  - Replaced the collapsed final-score boxplot with **Fig. 3**: a two-panel figure combining (a) a **100% stacked final-outcome bar chart (`0% / Partial / Full credit 100%`)** with exact `n/N` counts and (b) an **Empirical CDF (ECDF)** of attempts to full credit.

### 5. Randomization Unit, Lab Selection Rule, Balance Check, Delivery, Attrition & ITT vs. Per-Protocol *(R2-M5)*
- **Reviewer Critique:** Randomization unit, rationale for selecting labs `05, 06, 07, 09`, balance check, delivery rate, non-retry attrition, and ITT vs. per-protocol comparison were missing.
- **Action Taken:** Audited the full ProgFeed schedule in **Section II-A** and **Table II**:
  - Documented that all excluded labs used fixed single-arm assignments (`lab00/01/10/11/pre-labs` = no feedback, `lab02` = `tc`, `lab03` = `nl`), whereas `lab05, lab06, lab07, lab09` randomized at the **student–lab crossover level** (211 unique students; **191 = 90.5%** experienced all three arms).
  - Reported balance checks: failed-first shares `34.3%`, `34.0%`, `36.4%` ($\chi^2 = 0.39, p = 0.821$); first-attempt score ANOVA $F=0.81, p=0.447$.
  - Quantified **non-retry attrition** (`2/93 = 2.2%`, `4/91 = 4.4%`, `3/96 = 3.1%`) and **actual hint delivery among initially failing units** (`0.0%` control, `70.3%` `tc`, `81.2%` `nl`).
  - Added **Per-Protocol sensitivity models** restricting treatment arms to delivered hints ($D_i=1$, $n=235$, 137 clusters) in **Table III** and **Section III-B**.

### 6. Reproducibility Specifications, Supplementary ETL Benchmark Fixes & Structured Threats to Validity *(R1-Major 4; R2-M6; R2-M7)*
- **Reviewer Critique:** Missing software/hardware specs and repository URL; incomplete Threats to Validity lacking Internal/External/Construct/Statistical Conclusion structure, attrition bias, ceiling effects, small failed-first sample size, multiplicity, and clear differentiation from Heickal & Lan (2026); supplementary ETL benchmark stopped at 5,000 rows without speedup CIs or log axes.
- **Action Taken:**
  - Added **Table I** documenting exact runtime versions (`Windows 11, Python 3.13.13, pandas 3.0.2, statsmodels 0.15`), SHA-256 verification (fixing a 1-char checksum typo discovered during audit in `src/fetch_data.py`), and the public GitHub repository URL (`https://github.com/adiirgimbayevv/Methods_Adi_Alan`).
  - Restructured **Section IV-A** into explicit **Internal Validity**, **Construct Validity**, **Statistical Conclusion Validity**, and **External Validity & Ethical Responsibility** subsections, explicitly addressing attrition bias (2.2–4.4%), ceiling effects (90.1–92.7%), small per-arm sample sizes ($n=91\text{--}96$), multiplicity, missing student covariates, and ethical data privacy.
  - Explicitly delineated our methodological contribution relative to Heickal & Lan `[7]` in **Section I** and **Section III-B**.
  - Upgraded the supplementary repository ETL benchmark (`src/benchmark.py`, `src/process_data.py`, `src/visualize.py`) across the **full 17,385 rows** (`[100, 250, 500, 1000, 1500, 2000, 2500, 5000, 10000, 17385]`), localized the crossover near 2,000–2,500 rows, added **95% bootstrap CIs for speedup** (`6.41×`, 95% CI `[6.33×, 6.72×]` at 17,385 rows), aligned plots and tables consistently on **median** latency with **log-scaled axes**, renamed pandas to `Alternative (pandas groupby)`, and logged full CPU/RAM/OS/timer metadata.

---

## Response to Minor Comments *(R1-Minor 2–5; R2-m1–m7)*

| Comment ID | Reviewer Issue | Exact Revision Implemented |
| :--- | :--- | :--- |
| **R1-Minor 2** | Missing numbered captions, labels, and in-text `\ref{...}` citations | Added sequential IEEE captions (`Table I–III`, `Fig. 1–3`) with `\label{...}` and explicit `\ref{...}` references in prose prior to every float placement. |
| **R1-Minor 3** | Typographical rendering `"Al"` instead of `"AI"` | Audited the entire manuscript and replaced all instances; standardized terminology to `"LLM-generated feedback"`. |
| **R1-Minor 4 / R2-m1** | Ambiguous `"Units"` header, missing denominators `n/N`, undefined `pp`, unspecified CI type, excessive precision | Clarified header as `Student–lab units (N)`, reported explicit `n/N (%)` (`85/93 (91.4%)`, etc.), defined `percentage points (pp)` at first use, specified `"student-cluster bootstrap percentile 95% CI"`, and rounded means consistently to 1 decimal in Table II. |
| **R1-Minor 4 / R2-m2, m3** | Duplicate embedded plot titles, overlapping note on `Fig. 2`, truncated y-axis, degenerate boxplot | Removed all internal plot titles from figure graphics (`src/visualize_progfeed.py`, `src/visualize.py`), added `n=` labels to x-axes, eliminated all label collisions (visually verified at 300 DPI), plotted pairwise differences anchored around `0` in **Fig. 2a**, and replaced the degenerate boxplot with stacked outcome bars + ECDF in **Fig. 3**. |
| **R2-m4** | Inconsistent terminology (`hints` vs `feedback`, `AI` vs `LLM`) | Standardized terminology across title, abstract, text, tables, and figures: `"LLM-generated feedback"` as the intervention umbrella, with `"natural-language hints (nl)"` and `"test-case hints (tc)"` as specific arms. |
| **R1-Minor 5 / R2-m5** | Single APA source; missing ProgFeed repository URL | Added **13 peer-reviewed IEEE numeric references `[1]–[13]`** including the official ProgFeed GitHub dataset citation `[13]` and DOI/URLs. |
| **R2-m6, m7** | ETL speedup definition, `"Proposed"` label, linear-axis compression | Defined speedup explicitly as `Median(Baseline) / Median(Alternative)`, renamed to `Alternative (pandas groupby)`, and switched `fig1` and `fig2` in the repository to log-scaled axes. |
