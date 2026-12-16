# Section 4: Results, Cluster-Adjusted Inference & Discussion

**Title:** LLM-Generated Feedback and Short-Term Programming Outcomes: A Cluster-Adjusted Reanalysis of ProgFeed  
**Authors:** Adi Irgimbayev, Alan Shmyrin  
**Camera-Ready Paper:** [`../output/pdf/Task4_IEEE_Paper.pdf`](../output/pdf/Task4_IEEE_Paper.pdf)

## 4.1 Randomization Balance, Delivery & Per-Arm Outcomes

Across the four randomized labs (`lab05`, `lab06`, `lab07`, `lab09`; $N = 803$ student–lab units from 211 unique consenting students, 90.5% in all three arms), initial failure rates are balanced (`34.3%`, `34.0%`, `36.4%`; $\chi^2 = 0.39, p = 0.821$), non-retry attrition is low (`2.2%–4.4%`), and actual hint delivery among failures is `70.3%` (`tc`) and `81.2%` (`nl`).

| Assigned arm | Units ($N$) | Failed first $n$ (%) | First score (SD) | Delivered $n$ (%) | No-retry $n$ (%) | Full credit $n/N$ (%) | Raw gain [95% CI], pp | Hake gain | Attempts [med. min] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| No feedback | 271 | 93 (34.3%) | 30.9 (29.9) | 0 (0.0%) | 2 (2.2%) | 85/93 (91.4%) | 64.6 [58.5, 70.5] | 0.939 | 3.48 [10.4] |
| Test-case (`tc`) | 268 | 91 (34.0%) | 30.4 (29.0) | 64 (70.3%) | 4 (4.4%) | 82/91 (90.1%) | 63.2 [56.2, 70.4] | 0.907 | 3.71 [13.8] |
| **Nat.-lang. (`nl`)** | 264 | 96 (36.4%) | 25.9 (29.9) | 78 (81.2%) | 3 (3.1%) | **89/96 (92.7%)** | **68.5 [61.5, 74.8]** | 0.932 | **2.99 [5.7]** |

## 4.2 Formal Between-Arm Inference

1. **Primary Score-Gain & Attempt Contrasts (`nl` vs. control) Are Null After Headroom & Holm Adjustment:** Unadjusted `nl` vs. control gain ($+3.96$ pp, 95% CI $[-5.87, +13.32]$, $p = 0.427$, Holm $p = 0.854$, Hedges' $g = +0.12$) disappears in cluster-robust ANCOVA controlling for lab fixed effects and baseline first-attempt score ($R^2 = 0.654$, 157 student clusters: $\hat{\beta}_{\text{nl}} = -0.75$ pp, $p = 0.768$; $\hat{\beta}_{\text{tc}} = -1.82$ pp, $p = 0.546$). Hake normalized gains are virtually identical (`0.939`, `0.907`, `0.932`). On attempts to full credit, the primary `nl` vs. control reduction ($\Delta = -0.49$, nominal $p = 0.046$) does **not** survive Holm correction (**Holm $p = 0.092$**).
2. **Secondary Efficiency Signal (`nl` vs. `tc`):** As a **secondary** finding, only the `nl` vs. `tc` contrast survives Holm–Bonferroni correction (**$-0.72$ attempts**, 95% CI $[-1.29, -0.18]$, raw $p = 0.007$, **Holm $p = 0.022$**, Hedges' $g = -0.39$), alongside lower descriptive median resolution time (**5.7 min** vs. **10.4–13.8 min**).

![Between-arm contrasts and debugging efficiency](figures/fig3_feedback_score_gain.png)

![Ceiling breakdown and ECDF of attempts to full credit](figures/fig4_final_score_distribution.png)

## 4.3 Supplementary Local ETL Benchmark (Up to Full 17,385 Rows)

Vectorized `pandas groupby` incurs ~2.9 ms fixed setup overhead (slower below ~2,000 rows), crosses over between `2,000` (`0.96×`) and `2,500` (`1.22×`) rows, and reaches **`6.41×` median speedup** (95% CI `[6.33×, 6.72×]`; `3.77 ms` vs. `24.16 ms`) on the full `17,385`-row ProgFeed dataset.

![Log-log ETL benchmark scaling](figures/fig1_latency_vs_load.png)
