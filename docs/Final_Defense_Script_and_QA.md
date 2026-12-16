# Final Defense Playbook: 5-Minute Lightning Talk Script & Q&A Guide

**Authors:** Adi Irgimbayev & Alan Shmyrin (*School of Digital Technologies, Narxoz University*)  
**Pitch Deck:** `output/slides/Final_Pitch_Deck.pdf` (**4 slides**, 16:9 widescreen)  
**Target Timing:** Exact Final Exam 5-minute template (**60s / 90s / 90s / 60s** = `5:00` max, aiming for `4:45–4:55` with a 5–15s buffer) + **3:00 Q&A**

---

## Part 1: Second-by-Second Speaker Script (Split 50/50)

### Slide 1 (`0:00 – 1:00`, 60s) — **Speaker 1 (Adi): Motivation, Gap & Contributions**
> **[EN — ~135 words, ~55 sec]:**  
> "Good afternoon! I'm Adi, and with my partner Alan from Narxoz University we present our cluster-adjusted reanalysis of **ProgFeed**—a public UMass introductory Python dataset with 215 consenting students, 6,693 submissions, and 17,385 graded-test rows.  
> While LLM hints are widely deployed in programming labs, authentic classroom evaluations comparing **natural-language (`nl`)** and **test-case (`tc`)** hints face two hidden traps: unlimited retries create a **90 to 93% ceiling effect** in final scores, and raw score gains mechanically confound **starting-score headroom** with **within-student clustering**.  
> We test **primary** (`nl` vs. no feedback) and **secondary** (`nl` vs. `tc`, `tc` vs. no feedback) contrasts across the four randomized labs. Our three contributions are: a SHA-256-verified reproducible pipeline with tracked run logs, a full headroom and ANCOVA audit, and an exploratory secondary efficiency finding."

> **[RU — ~55 сек]:**  
> «Добрый день! Я Ади, и вместе с Аланом из Университета Нархоз мы представляем кластерный реанализ открытого датасета **ProgFeed** (UMass: 215 студентов курса Python, 6 693 отправки кода, 17 385 строк автогрейдера).  
> В реальных аудиториях сравнение **текстовых (`nl`)** и **тест-кейс (`tc`)** подсказок от LLM сталкивается с двумя ловушками: неограниченные пересдачи дают **эффект потолка 90–93%**, а сырой прирост балла смешивает **запас роста от первого балла** и **внутристуденческую кластеризацию**.  
> Мы проверяем **первичный** контраст (`nl` против контроля) и **вторичные** (`nl` против `tc`, `tc` против контроля) в четырёх рандомизированных лабах. Наш вклад — воспроизводимый пайплайн с SHA-256 и логами прогона, аудит ANCOVA и аккуратное выделение вторичного сигнала по эффективности отладки».

---

### Slide 2 (`1:00 – 2:30`, 90s) — **Speaker 1 (Adi): Architecture, Randomization & Statistical Design**
> **[EN — ~195 words, ~82 sec]:**  
> "Here is our four-stage reproducible pipeline. Starting from 17,385 raw test rows verified by SHA-256, we aggregate test results into 6,693 submission scores via Equation 1, then construct **803 student-lab trajectories** across labs 05, 06, 07, and 09—the only four labs in ProgFeed that actually randomized all three feedback arms.  
> Because hints trigger only after an error, our analytical subset consists of the **280 initially failing units** across 157 students. Crucially, our randomization audit uncovered a **within-student crossover design**: **90.5% of students (191 of 211)** appeared in all three arms across labs. Treating repeated labs from the same student as independent would understate standard errors, so we use **5,000-draw student-cluster bootstrap contrasts (seed = 42)** with Holm–Bonferroni multiplicity adjustment, alongside **cluster-robust ANCOVA OLS (Equation 3)** controlling for lab fixed effects and first-attempt score.  
> Baseline balance holds cleanly: initial failure rates are 34 to 36% ($\chi^2 p = 0.821$) and baseline scores do not differ ($p = 0.447$). We also separate assigned arm from actual hint delivery—70.3% in `tc` and 81.2% in `nl`—with non-retry attrition of 2.2 to 4.4%, and run per-protocol sensitivity checks. Over to Alan for the empirical results."

> **[RU — ~82 сек]:**  
> «Перед вами четырёхэтапный воспроизводимый пайплайн. Из 17 385 проверенных по SHA-256 тестовых строк мы по Формуле 1 собираем 6 693 попытки, а затем **803 траектории студент × лаба** в лабах 05, 06, 07 и 09 — это единственные четыре лабы с реальной рандомизацией всех трёх групп.  
> Так как подсказки выдавались только после ошибки, анализ строится на **280 неудачных первых попытках** (157 студентов). Наш аудит выявил **внутристуденческий crossover**: **90.5% студентов (191 из 211)** побывали во всех трёх группах. Поэтому обычные тесты некорректны — мы используем **кластерный бутстрэп по студентам (5 000 выборок, seed = 42)** с поправкой Холма и **кластерную ANCOVA OLS (Формула 3)** с фиксированными эффектами лаб и контролем первого балла.  
> Баланс подтверждён ($\chi^2 p = 0.821$, ANOVA $p = 0.447$). Мы также разделяем назначенную группу и фактическую доставку подсказки (70.3% в `tc` и 81.2% в `nl`, отсев 2.2–4.4%) и проводим per-protocol проверку. Передаю слово Алану для результатов».

---

### Slide 3 (`2:30 – 4:00`, 90s) — **Speaker 2 (Alan): Empirical Results & Trade-Offs (PI 4.3)**
> **[EN — ~205 words, ~85 sec]:**  
> "Thank you, Adi. Our empirical findings carefully separate **primary null results** from a **secondary efficiency signal**.  
> First, on **Panel (a)**, raw score gain looks slightly higher for natural-language hints—plus 3.96 points over no feedback—but its 95% cluster interval crosses zero ($p = 0.427$). That apparent edge comes purely from headroom: the `nl` arm happened to start 5 points lower by chance. Once **ANCOVA** controls for lab difficulty and first-attempt score ($R^2 = 0.654$), the primary contrast vanishes to **minus 0.75 points ($p = 0.768$)**, and Hake normalized gain is nearly identical at 0.91 to 0.94.  
> Second, on **Panel (b)**, our **primary** efficiency contrast—`nl` versus no feedback—shows minus 0.49 attempts (nominal $p = 0.046$), which does **not** survive Holm–Bonferroni correction (**Holm $p = 0.092$**). Only the **secondary** contrast between `nl` and `tc` survives Holm adjustment: **minus 0.72 fewer attempts (Holm $p = 0.022$, Hedges' $g = -0.39$)**, alongside a median resolution time of **5.7 minutes** versus 10.4 for control and 13.8 for `tc`.  
> Below the figure, two trade-offs complete the picture: 90 to 93% full-credit saturation blinds final grades while ECDF shows 91% of `nl` units solved by attempt 4 versus 76.8% for `tc`; and our supplementary ETL benchmark across all 17,385 rows shows `pandas` paying ~2.9 ms setup overhead before reaching a **6.4× speedup** at full scale."

> **[RU — ~85 сек]:**  
> «Спасибо, Ади. Наши результаты чётко разделяют **нулевые первичные эффекты** и **вторичный сигнал по эффективности**.  
> Во-первых, на **Панели (a)** сырой прирост балла кажется выше у `nl` (+3.96 п.п. к контролю), но 95% кластерный интервал пересекает ноль ($p = 0.427$). Причина — случайный запас роста: стартовый балл в `nl` был на 5 пунктов ниже. Как только **ANCOVA** учитывает сложность лаб и первый балл ($R^2 = 0.654$), первичный контраст исчезает до **−0.75 п.п. ($p = 0.768$)**, а прирост Хейка одинаков (0.91–0.94).  
> Во-вторых, на **Панели (b)** **первичный** контраст по попыткам (`nl` против контроля) даёт −0.49 попытки (номинально $p = 0.046$), но **не проходит** поправку Холма (**Holm $p = 0.092$**). После поправки Холма статистически значим только **вторичный** контраст `nl` против `tc`: **−0.72 попытки (Holm $p = 0.022$, Hedges' $g = -0.39$)** при медианном времени решения **5.7 мин** против 10.4 в контроле и 13.8 в `tc`.  
> Внизу показаны два trade-off: потолок 90–93% скрывает различия в финальном балле, хотя к 4-й попытке в `nl` решено 91% работ против 76.8% в `tc`; а в дополнительном ETL-бенчмарке на всех 17 385 строках `pandas` окупает накладные расходы ~2.9 мс и даёт ускорение **6.4×** на полном объёме».

---

### Slide 4 (`4:00 – 5:00`, 60s) — **Speaker 1 (Adi): Limitations, Ethics, Conclusions & Future Work**
> **[EN — ~130 words, ~55 sec]:**  
> "To close, we emphasize four transparent validity boundaries: post-failure conditioning with 70 to 81% delivery and 2.2 to 4.4% attrition; construct validity—**ProgFeed contains no critical-thinking scale or delayed unaided post-test**, so faster assisted debugging does not prove long-term mastery; modest per-arm failing sizes ($n = 91\text{–}96$); and single-course external scope.  
> Ethically, we analyze strictly consenting de-identified CC BY 4.0 records, keep raw student rows out of GitHub, and enforce SHA-256 verification. One command—`python run_all.py`—reproduces every table and writes our tracked `results/pipeline_run.log`, with camera-ready LaTeX source in `docs/task4_ieee.tex`.  
> Our take-home message: primary contrasts against no feedback are null after baseline and Holm adjustment, while natural-language hints show a promising secondary efficiency edge over test-case hints that future work should pair with unaided post-tests. Thank you—we welcome your questions!"

> **[RU — ~55 сек]:**  
> «В завершение — четыре честных ограничения: условие на первую ошибку с доставкой 70–81% и отсевом 2.2–4.4%; конструктная валидность — **в ProgFeed нет шкалы критического мышления или пост-теста без ИИ**, поэтому быстрая отладка с подсказкой не доказывает долгосрочного усвоения; умеренный размер подвыборки ($n = 91\text{–}96$) и один курс Python.  
> Этически используются только обезличенные данные CC BY 4.0 с согласием, сырой CSV исключён из GitHub и проверяется по SHA-256. Одна команда `python run_all.py` воспроизводит расчёты и сохраняет лог `results/pipeline_run.log`, а исходник статьи лежит в `docs/task4_ieee.tex`.  
> Главный вывод: первичные контрасты к контролю статистически не значимы после поправки Холма и ANCOVA, а текстовые подсказки показывают перспективный вторичный выигрыш по эффективности относительно тест-кейсов, который в будущем нужно проверять пост-тестами без ИИ. Спасибо, готовы ответить на вопросы!»

---

## Part 2: Committee Q&A Bank (PI 3.2, PI 4.3 & Peer Review Follow-Ups)

1. **Q: Why do you call the attempts reduction a *secondary* finding instead of a primary win?**
   - **A:** "Statistical rigor and multiplicity discipline. Our pre-specified primary contrast was `nl` versus `no_feedback`. On attempts to full credit, `nl` vs. `no_feedback` is `-0.49` attempts (`nominal p = 0.046`), which becomes **Holm-adjusted $p = 0.092$**—non-significant at $\alpha = 0.05$. Only the **secondary** pairwise contrast between `nl` and `tc` (`-0.72` attempts, **Holm $p = 0.022$**, Hedges' $g = -0.39$) survives Holm–Bonferroni correction, so we explicitly frame it as an exploratory secondary signal rather than overclaiming."

2. **Q: Why did you remove Critical Thinking claims from your final paper when earlier tasks mentioned it?**
   - **A:** "Scientific honesty and construct validity. When we replaced our early synthetic scaffold with real classroom data (`ProgFeed`), we verified that ProgFeed records autograder test scores and retry trajectories, not a validated critical-thinking instrument. Rather than fabricating claims, we scoped the paper strictly to empirical programming outcomes and debugging efficiency, documenting the absence of a CT scale under Construct Validity."

3. **Q: Why did the raw `+3.96 pp` advantage for natural-language hints disappear in your ANCOVA model (`-0.75 pp, p = 0.768`)?**
   - **A:** "Mechanical headroom. Among initially failing units, the `nl` arm started 5.0 points lower by chance (`25.9%` vs. `30.9%` in control). Because 90–93% of students in all arms eventually hit 100%, a group that starts 5 points lower automatically gains ~5 more points to hit the ceiling. Once ANCOVA controls for `first_score_pct` ($\hat{\beta}_1 = -0.885, p < 0.001$) and lab fixed effects, $R^2$ jumps from `0.005` to `0.654` and the score gap disappears—confirmed by identical Hake normalized gains (`0.91–0.94`)."

4. **Q: Why didn't you just run a standard two-sample t-test across the 280 failing rows?**
   - **A:** "Independence is violated. Our randomization audit showed that 191 of 211 students (90.5%) appeared in all three arms across the four labs. Treating repeated labs from the same student as independent underestimates standard errors. We therefore used **student-cluster bootstrap resampling (5,000 draws, seed 42)** across the combined two-arm student pool and **student-clustered standard errors** in OLS (`cov_type='cluster'`), plus **Holm–Bonferroni** multiplicity control."

5. **Q: Why did `test-case hints` take slightly more attempts (`3.71`) and time (`13.8 min`) than `no feedback` (`3.48`, `10.4 min`)?**
   - **A:** "First, `tc` vs. `no_feedback` is not statistically significant (`+0.22` attempts, $p = 0.471$), so we do not claim `tc` hurts students compared to no feedback. However, `nl` outperforms `tc` (`-0.72` attempts, Holm $p = 0.022$). Pedagogically, a raw failing test case tells a novice *what* input failed without locating *why*, which can invite trial-and-error submissions, whereas a natural-language explanation points directly to the conceptual bug."

6. **Q: How did you handle the gap between assigned feedback (`Assigned arm`) and actual delivered hints (`Delivered feedback`)?**
   - **A:** "Even among initially failing units, hint text was delivered in `70.3%` (`64/91`) of `tc` units and `81.2%` (`78/96`) of `nl` units. We kept **Intention-to-Treat (ITT)** as our primary analysis to preserve randomization, and added a **Per-Protocol sensitivity model (Model M5)** restricting treatment arms to actually delivered hints ($n = 235$, 137 clusters), where ANCOVA $\hat{\beta}_{\text{nl}} = +2.81$ pp ($p = 0.163$) confirms our main conclusions are robust."

7. **Q: Why did you choose `No feedback` and `Python row loop` as your baselines? (PI 4.3)**
   - **A:** "In the classroom study, `no_feedback` is the authentic randomized control arm inside ProgFeed, isolating the incremental effect of LLM hints beyond standard autograder pass/fail results. In the supplementary ETL benchmark, a pure-Python dictionary row loop is the standard unvectorized $O(n)$ baseline that clearly reveals the trade-off against `pandas groupby`'s fixed ~2.9 ms setup overhead (crossover near 2,000–2,500 rows, `6.41×` speedup at full 17,385-row scale)."

8. **Q: What are your ethical, data-privacy, and reproducibility guardrails? (PI 4.3)**
   - **A:** "We strictly filter to consenting students (`consented == True`), use only de-identified public records under CC BY 4.0, exclude raw student CSVs from GitHub via `.gitignore`, verify integrity via cryptographic `SHA-256` inside `src/fetch_data.py`, and commit the clean main-run output log (`results/pipeline_run.log`) and aggregate summary (`results/progfeed_summary.json`) with zero student-level records."
