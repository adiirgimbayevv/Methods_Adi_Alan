# LLM-Generated Feedback and Short-Term Programming Outcomes: A Cluster-Adjusted Reanalysis of ProgFeed

![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)
![Status](https://img.shields.io/badge/status-Camera--Ready%20IEEE%20Complete-brightgreen.svg)

**Authors:** Adi Irgimbayev, Alan Shmyrin (*School of Digital Technologies, Narxoz University, Almaty, Kazakhstan*)  
**Camera-Ready 4-Page IEEE Paper (compiled via LaTeX `IEEEtran` in Overleaf):** [`output/pdf/Task4_IEEE_Paper.pdf`](output/pdf/Task4_IEEE_Paper.pdf)  
**LaTeX Source & 1-Click Overleaf Bundle:** [`docs/task4_ieee.tex`](docs/task4_ieee.tex) + [`docs/task4_references.bib`](docs/task4_references.bib) | [`docs/overleaf_upload.zip`](docs/overleaf_upload.zip)  
**Peer Review Response Letter (Task 5):** [`docs/Task5_Response_Letter.md`](docs/Task5_Response_Letter.md)  
**5-Minute Pitch Deck (4 slides, 60/90/90/60s):** [`output/slides/Final_Pitch_Deck.pdf`](output/slides/Final_Pitch_Deck.pdf) | **Defense Script & Q&A:** [`docs/Final_Defense_Script_and_QA.md`](docs/Final_Defense_Script_and_QA.md)  
**Main Run Output Logs:** [`results/pipeline_run.log`](results/pipeline_run.log) | [`results/progfeed_summary.json`](results/progfeed_summary.json)  
**Research Data:** [ProgFeed Public Dataset](https://github.com/umass-ml4ed/progFeed-dataset-public) (UMass ML4ED Lab, CC BY 4.0; Heickal & Lan, PMLR 339, 2026)

---

## 1. Overview & Research Question

This repository provides a **fully reproducible, cluster-adjusted reanalysis** of the public, de-identified **ProgFeed** classroom dataset (**17,385 graded-test rows**, **6,693 submissions**, **215 consenting introductory Python students**).

> **Research Question:** Among initially failing student–lab units in the four randomized ProgFeed labs (`lab05`, `lab06`, `lab07`, `lab09`), how do assigned **natural-language hints (`nl`)**, **test-case hints (`tc`)**, and **no-feedback control (`no_feedback`)** compare on (i) **baseline-adjusted score gains** and (ii) **debugging efficiency** (submissions and time required to reach full credit)?

- **Primary Contrast:** `nl` vs. `no_feedback` ($H_0\!: \Delta = 0$; $H_1\!: \Delta \neq 0$); secondary contrasts (`tc` vs. `no_feedback`, `nl` vs. `tc`) adjusted via **Holm–Bonferroni**.
- **Scope Honesty:** ProgFeed measures autograder programming outcomes and submission behavior, **not** critical thinking, delayed retention, or unaided transfer. No critical-thinking claims are made.

---

## 2. One-Click Reproducibility

Raw student-level records are **never committed** to this repository (excluded via `.gitignore` for privacy). Running `run_all.py` automatically downloads the pinned ProgFeed CSV, verifies its cryptographic **SHA-256** checksum, runs all cluster-bootstrap & ANCOVA models, runs the supplementary ETL benchmark, exports all figures, verifies every headline number against Tables II–III, and saves the complete timestamped run log to [`results/pipeline_run.log`](results/pipeline_run.log) and [`results/progfeed_summary.json`](results/progfeed_summary.json):

```bash
python -m pip install -r requirements.txt
python run_all.py
```

*(Note: `output/pdf/Task4_IEEE_Paper.pdf` is compiled directly from [`docs/task4_ieee.tex`](docs/task4_ieee.tex) using `\documentclass[conference]{IEEEtran}` in Overleaf. By default `run_all.py` preserves this LaTeX-compiled PDF and rebuilds all data, tables, figures, logs, and the 4-slide pitch deck; pass `--rebuild-preview` only if you want to generate a local HTML→PDF preview without LaTeX.)*

---

## 3. Key Empirical Findings (`ProgFeed`, Randomized Labs 05, 06, 07, 09)

Only `lab05`, `lab06`, `lab07`, and `lab09` randomized feedback assignment (at the **student–lab crossover level**: 803 units across 211 unique students; **191/211 = 90.5%** experienced all three arms). Balance checks confirm randomization integrity: failed-first shares are `34.3%`, `34.0%`, `36.4%` ($\chi^2 = 0.39, p = 0.821$), and baseline failed-first scores do not differ significantly (ANOVA $F = 0.81, p = 0.447$).

### Table 1: Randomization Balance, Delivery, Attrition & Per-Arm Outcomes (`data/processed/student_outcomes_summary.csv`)

| Assigned arm | Units ($N$) | Failed first $n$ (%) | First score mean (SD) | Delivered $n$ (%) | No-retry attrition $n$ (%) | Full credit $n/N$ (%) | Raw gain [95% CI], pp | Hake gain | Attempts [med. min] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| No feedback | 271 | 93 (34.3%) | 30.9 (29.9) | 0 (0.0%) | 2 (2.2%) | 85/93 (91.4%) | 64.6 [58.5, 70.5] | 0.939 | 3.48 [10.4] |
| Test-case (`tc`) | 268 | 91 (34.0%) | 30.4 (29.0) | 64 (70.3%) | 4 (4.4%) | 82/91 (90.1%) | 63.2 [56.2, 70.4] | 0.907 | 3.71 [13.8] |
| **Natural-language (`nl`)** | 264 | 96 (36.4%) | 25.9 (29.9) | 78 (81.2%) | 3 (3.1%) | **89/96 (92.7%)** | **68.5 [61.5, 74.8]** | 0.932 | **2.99 [5.7]** |

### Table 2: Formal Pairwise Contrasts (5,000 Student-Cluster Draws, seed = 42) & Cluster-Robust ANCOVA (`progfeed_pairwise_contrasts.csv`, `progfeed_regression_results.csv`)

| Outcome / Model | Analysis set | Contrast | Estimate | 95% Cluster CI | Raw $p$ | Holm $p$ | Hedges' $g$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Raw score gain (pp) | ITT ($n=280$) | `nl` vs. None (primary) | $+3.96$ | $[-5.87, +13.32]$ | 0.427 | 0.854 | $+0.12$ |
| Raw score gain (pp) | ITT ($n=280$) | `tc` vs. None | $-1.37$ | $[-10.51, +7.88]$ | 0.788 | 0.854 | $-0.04$ |
| Raw score gain (pp) | ITT ($n=280$) | `nl` vs. `tc` | $+5.32$ | $[-4.33, +15.17]$ | 0.285 | 0.854 | $+0.15$ |
| ANCOVA gain (Lab FE + first score, $R^2=0.654$) | ITT (157 clusters) | `nl` vs. None ($\beta_{\text{nl}}$) | $-0.75$ | $[-5.71, +4.22]$ | 0.768 | — | — |
| ANCOVA gain (Lab FE + first score, $R^2=0.654$) | ITT (157 clusters) | `tc` vs. None ($\beta_{\text{tc}}$) | $-1.82$ | $[-7.71, +4.08]$ | 0.546 | — | — |
| ANCOVA gain ($R^2=0.739$, delivered hints) | Per-Protocol ($n=235$) | `nl` vs. None ($\beta_{\text{nl}}$) | $+2.81$ | $[-1.14, +6.77]$ | 0.163 | — | — |
| Hake normalized gain | ITT ($n=280$) | `nl` vs. None (primary) | $-0.007$ | $[-0.075, +0.059]$ | 0.861 | 1.000 | $-0.03$ |
| Attempts to full credit | ITT solved ($n=256$) | `nl` vs. None (primary) | $-0.49$ | $[-1.05, -0.01]$ | 0.046 | 0.092 | $-0.30$ |
| Attempts to full credit | ITT solved ($n=256$) | `tc` vs. None | $+0.22$ | $[-0.41, +0.83]$ | 0.471 | 0.471 | $+0.10$ |
| **Attempts to full credit** | **ITT solved ($n=256$)** | **`nl` vs. `tc`** | **$-0.72$** | **$[-1.29, -0.18]$** | **0.007** | **0.022** | **$-0.39$** |

**Headline Takeaway:**
1. **Primary contrasts (`nl` vs. no feedback) are null after headroom and Holm correction:** Because 90.1–92.7% of failing units reach 100% credit, raw score gains reflect starting-score headroom (`nl` started 5.0 pp lower); controlling for lab fixed effects and baseline score eliminates the score gap ($\hat{\beta}_{\text{nl}} = -0.75$ pp, $p=0.768$; Hake gain $0.91\text{--}0.94$). On attempts to full credit, the primary `nl` vs. no-feedback difference ($\Delta = -0.49$, nominal $p = 0.046$) does **not** survive Holm correction (**Holm $p = 0.092$**).
2. **Secondary efficiency signal (`nl` vs. `tc`):** As a **secondary** finding, only the `nl` vs. `tc` contrast survives Holm–Bonferroni correction (**$-0.72$ attempts**, 95% CI $[-1.29, -0.18]$, **Holm $p = 0.022$**, Hedges' $g = -0.39$), alongside lower descriptive median resolution time (**5.7 min** vs. **10.4–13.8 min**).

![Between-arm contrasts and debugging efficiency](reports/figures/fig3_feedback_score_gain.png)

![Ceiling effect outcome breakdown and ECDF of attempts](reports/figures/fig4_final_score_distribution.png)

---

## 4. Supplementary Local ETL Benchmark (`100` to Full `17,385` Rows)

To evaluate computational trade-offs of local classroom analytics aggregation (archived separately from the 4-page IEEE paper per peer review feedback), `src/benchmark.py` and `src/process_data.py` time `Baseline (Python row loop)` vs. `Alternative (pandas groupby)` across **10 log-spaced sizes up to the full 17,385 ProgFeed rows** (`5` warm-up + `30` measured runs per condition = `700` runs $\rightarrow$ `600` measured; `0%` errors; `perf_counter_ns` excluding slice creation).

| Input rows | Baseline median (ms) | Alternative (`pandas`) median (ms) | Baseline $p_{95}$ (ms) | Alternative $p_{95}$ (ms) | Median Speedup [95% Boot CI] |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 100 | **0.263** | 2.849 | 0.288 | 2.993 | 0.09× [0.09×, 0.10×] |
| 500 | **0.787** | 3.042 | 0.838 | 3.523 | 0.26× [0.25×, 0.28×] |
| 1,000 | **1.703** | 2.800 | 1.862 | 3.238 | 0.61× [0.60×, 0.63×] |
| 1,500 | **2.134** | 2.774 | 2.249 | 2.984 | 0.77× [0.76×, 0.78×] |
| 2,000 | **2.833** | 2.953 | 3.019 | 3.168 | 0.96× [0.93×, 0.98×] |
| 2,500 | 3.542 | **2.893** | 3.704 | **3.108** | **1.22× [1.20×, 1.24×]** |
| 5,000 | 6.933 | **3.065** | 7.117 | **3.294** | **2.26× [2.23×, 2.29×]** |
| 10,000 | 13.685 | **3.456** | 15.134 | **3.728** | **3.96× [3.92×, 4.01×]** |
| **17,385 (Full)** | 24.156 | **3.766** | 26.626 | **3.938** | **6.41× [6.33×, 6.72×]** |

![Supplementary ETL log-log latency scaling](reports/figures/fig1_latency_vs_load.png)

---

## 5. Repository Structure

```text
Methods_Adi_Alan/
├── run_all.py                             # 1-click reproduction & metric verification script
├── requirements.txt                       # Compatible pinned Python dependencies
├── Dockerfile                             # Reproducible container running run_all.py
├── configs/config.yaml                    # Centralized configuration (seed = 42, 100..17,385 rows)
├── data/
│   ├── raw/
│   │   ├── progfeed/                      # Downloaded locally via fetch_data.py (gitignored)
│   │   └── test_run.jsonl                 # Measured local ETL timings (no student rows)
│   └── processed/
│       ├── student_outcomes_summary.csv   # Per-arm balance, delivery, attrition & outcomes
│       ├── progfeed_pairwise_contrasts.csv# Cluster-bootstrap deltas, Holm p, Hedges' g
│       ├── progfeed_regression_results.csv# Cluster-robust ANCOVA OLS (M1-M5)
│       ├── progfeed_balance_by_lab.csv    # Per-lab randomization balance check
│       ├── progfeed_analysis_metadata.json# Randomization audit & runtime environment
│       └── metrics_summary.csv            # Supplementary ETL benchmark summary + speedup CIs
├── docs/
│   ├── task4_ieee.tex                     # Official IEEEtran 4-page LaTeX manuscript (Overleaf)
│   ├── task4_references.bib               # 13 clean IEEE peer-reviewed references
│   ├── overleaf_upload.zip                # 1-click Overleaf bundle (.tex + .bib + vector .pdf figs)
│   ├── Task5_Response_Letter.md           # Point-by-point Peer Review Response Letter
│   ├── Final_Defense_Script_and_QA.md     # 5-min pitch script (60/90/90/60s) & Q&A bank
│   ├── domain_model.md                    # Formal mathematical model & notation
│   └── Task2_Methodology_Card.pdf         # Earlier Task 2 artifact
├── notebooks/
│   └── 01_data_analysis.ipynb             # Fully executed reproducible Jupyter notebook
├── output/
│   ├── pdf/Task4_IEEE_Paper.pdf           # 4-page IEEE paper PDF (preview / Overleaf target)
│   └── slides/Final_Pitch_Deck.pdf        # 4-slide 5-minute Lightning Talk pitch deck
├── results/
│   ├── pipeline_run.log                   # Full timestamped raw execution log of main run
│   └── progfeed_summary.json              # Verified aggregate metrics & SHA-256 audit
├── reports/
│   ├── paper_section_4.md                 # Results & Discussion markdown summary
│   └── figures/                           # Clean vector .pdf + 300 DPI .png plots (fig1-fig4)
└── src/
    ├── fetch_data.py                      # Pinned ProgFeed downloader + SHA-256 check
    ├── analyze_progfeed.py                # Aggregation, cluster bootstrap, Holm & ANCOVA OLS
    ├── visualize_progfeed.py              # IEEE ProgFeed multi-panel figures (fig3-fig4)
    ├── benchmark.py                       # Supplementary ETL benchmark (100..17,385 rows)
    ├── process_data.py                    # Warm-up filter, 1.5x IQR flagging, speedup CIs
    ├── visualize.py                       # Log-scale ETL figures (fig1-fig2)
    ├── build_task4_pdf.py                 # Local HTML->PDF preview builder (non-TeX fallback)
    └── build_pitch_deck.py                # 4-slide 16:9 Pitch Deck PDF builder
```

---

## 6. Attribution & License

- **Dataset & Source Study:** Heickal, H. & Lan, A. (2026). *"A Classroom Study of LLM-Generated Feedback Intervention in Introductory Programming."* PMLR 339, 12–21. Dataset: [ProgFeed Public Repository](https://github.com/umass-ml4ed/progFeed-dataset-public) (CC BY 4.0).
- **Code License:** Released under the [MIT License](LICENSE).
