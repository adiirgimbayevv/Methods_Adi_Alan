# Domain Model: LLM-Generated Feedback and Short-Term Programming Outcomes

## 1. Scope and Randomization Structure

The empirical unit is a student's trajectory in one randomized programming lab (`student × lab`). The public ProgFeed dataset (Heickal & Lan, 2026; CC BY 4.0) contains 17,385 graded-test rows across 6,693 submissions from 215 consenting introductory Python students. Auditing the course schedule confirms that only four labs (`lab05`, `lab06`, `lab07`, `lab09`) used randomized feedback assignment; all other labs had fixed single-arm schedules.

Randomization operated at the **student–lab crossover level**: across 211 active consenting students in labs 05–09 (803 student–lab units), **191 students (90.5%)** experienced all three arms (`no_feedback`, `tc`, `nl`). **Critical thinking is not measured in ProgFeed and is outside all empirical claims.**

## 2. Feedback Conditions and Exposure Coding

- $A_i = 0$: No LLM feedback (control baseline)
- $A_i = 1$: Generated failing test-case hint (`tc`)
- $A_i = 2$: Natural-language explanation hint (`nl`)

$A_i$ denotes assigned arm (Intention-to-Treat, ITT), while $D_i \in \{0, 1\}$ indicates whether non-empty hint text was actually delivered. Because hints trigger only upon errors, $A_i$ and $D_i$ are tracked separately ($D_i = 1$ in 70.3% of `tc` and 81.2% of `nl` initially failing units).

## 3. Mathematical Formulation and Outcomes

For student–lab unit $i$, chronological submission $t \in \{1, \dots, T_i\}$, and graded test row $j$ with earned points $s_{ijt}$ and maximum points $m_{ijt}$, submission percentage score is:

$$
Y_{it} = 100 \frac{\sum_j s_{ijt}}{\sum_j m_{ijt}}, \qquad 0 \le Y_{it} \le 100.
$$

For initially failing units ($Y_{i1} < 99.999\%$, $n = 280$ across $157$ student clusters), raw score gain $G_i$ and Hake normalized gain $g_i$ are:

$$
G_i = Y_{iT_i} - Y_{i1}, \qquad g_i = \frac{Y_{iT_i} - Y_{i1}}{100 - Y_{i1}}.
$$

To overcome the 90.1–92.7% full-credit ceiling effect, debugging efficiency among solved units ($\max_t Y_{it} \ge 99.999\%$, $n = 256$) is defined via attempts to full credit $K_i = \min\{t : Y_{it} \ge 99.999\%\}$ and elapsed resolution time (minutes from $t=1$ to $t=K_i$).

## 4. Formal Hypothesis Testing and Cluster-Robust ANCOVA

With `nl` vs. `no_feedback` designated as the primary contrast ($H_0\!: \Delta = 0$; $H_1\!: \Delta \neq 0$) and `tc` vs. `no_feedback` and `nl` vs. `tc` as Holm–Bonferroni adjusted secondary contrasts, pairwise differences $\Delta_{a,b} = \bar{M}_a - \bar{M}_b$ are estimated via **student-cluster bootstrap resampling** ($B = 5{,}000$, seed $= 42$) across the combined two-arm student pool, accompanied by Hedges' $g$.

To control for lab difficulty and baseline first-attempt headroom simultaneously, we fit cluster-robust ANCOVA OLS minimizing empirical squared error $\mathcal{L}(\boldsymbol{\theta}) = \frac{1}{n}\sum_{i=1}^n (G_i - \mathbf{x}_i^\top \boldsymbol{\theta})^2$ with student-clustered standard errors:

$$
G_i = \beta_0 + \beta_{\text{tc}}\mathbb{I}(A_i=1) + \beta_{\text{nl}}\mathbb{I}(A_i=2) + \beta_1 Y_{i1} + \sum_{\ell}\gamma_\ell \mathbb{I}(L_i=\ell) + \varepsilon_i.
$$

## 5. Supplementary Local ETL Benchmark Metrics

Archived separately from the 4-page IEEE paper, `src/benchmark.py` and `src/process_data.py` time `Baseline (Python row loop)` against `Alternative (pandas groupby)` across 10 input sizes (`100` to full `17,385` ProgFeed rows; 5 warm-up + 30 measured runs per condition). Metrics include median latency, $p_{95}$, $p_{99}$, non-destructive $1.5\times\text{IQR}$ outlier rate, runtime exception rate (`0%`), and median speedup ratio $S(N) = \text{Median}(L_{\text{base}}) / \text{Median}(L_{\text{alt}})$ with 95% bootstrap CIs ($B=2{,}000$, seed $= 42$).

## 6. Notation

| Symbol | Meaning |
| :--- | :--- |
| $i, j, t$ | Student–lab unit, graded test row, chronological submission index |
| $A_i, D_i, L_i$ | Assigned feedback arm, delivered-hint indicator, randomized lab (`lab05–09`) |
| $s_{ijt}, m_{ijt}$ | Earned and maximum autograder points on test row $j$ |
| $Y_{it}, G_i, g_i$ | Submission score (%), raw score gain (pp), Hake normalized gain |
| $K_i, T_i$ | Attempts to first full credit ($\ge 99.999\%$), total observed submissions |
| $\Delta_{a,b}, g$ | Pairwise between-arm mean difference and Hedges' $g$ effect size |
| $\mathcal{L}(\boldsymbol{\theta})$ | Empirical OLS mean squared error objective |
| $B, s$ | Bootstrap resamples ($5{,}000$ study / $2{,}000$ ETL), fixed seed $s = 42$ |
