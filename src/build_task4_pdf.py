"""Build a local HTML->PDF preview of the 4-page IEEE paper (output/pdf/Task4_IEEE_Paper.pdf).

NOTE: The official LaTeX conference source is docs/task4_ieee.tex +
docs/task4_references.bib (also packaged in docs/overleaf_upload.zip for
1-click Overleaf compilation with IEEEtran). This script provides a synchronized
local preview PDF when pdflatex is not installed on the local machine.
"""
from __future__ import annotations

import base64
import shutil
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "reports" / "figures"
OUT_PDF = ROOT / "output" / "pdf" / "Task4_IEEE_Paper.pdf"


def render_equation_b64(latex_expr: str, fontsize: float = 11.5) -> str:
    """Render a LaTeX math expression via matplotlib Computer Modern to base64 PNG."""
    plt.rcParams["mathtext.fontset"] = "cm"
    fig = plt.figure(figsize=(0.01, 0.01), dpi=300)
    fig.patch.set_alpha(0.0)
    text = fig.text(0.0, 0.0, f"${latex_expr}$", fontsize=fontsize, color="#000000")
    fig.canvas.draw()
    bbox = text.get_window_extent(renderer=fig.canvas.get_renderer())
    width_in = bbox.width / 300.0 + 0.06
    height_in = bbox.height / 300.0 + 0.06
    fig.set_size_inches(width_in, height_in)
    text.set_position((0.03 / width_in, 0.03 / height_in))
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        fig.savefig(tmp_path, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.02)
        plt.close(fig)
        return base64.b64encode(tmp_path.read_bytes()).decode("ascii")
    finally:
        tmp_path.unlink(missing_ok=True)


def img_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def find_browser() -> str:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if Path(path).exists():
            return path
    for cmd in ("msedge", "chrome", "google-chrome", "chromium"):
        found = shutil.which(cmd)
        if found:
            return found
    raise RuntimeError("No Chromium/Edge browser found for headless PDF rendering.")


def build_html() -> str:
    eq1 = render_equation_b64(r"Y_{it} = 100 \frac{\sum_j s_{ijt}}{\sum_j m_{ijt}}, \quad 0 \leq Y_{it} \leq 100", 11.0)
    eq2 = render_equation_b64(r"G_i = Y_{iT_i} - Y_{i1}, \quad g_i = \frac{Y_{iT_i} - Y_{i1}}{100 - Y_{i1}} \;\; (Y_{i1}<100)", 10.5)
    eq3 = render_equation_b64(r"G_i = \beta_0 + \beta_{\mathrm{tc}}\mathbf{1}(A_i=1) + \beta_{\mathrm{nl}}\mathbf{1}(A_i=2) + \beta_1 Y_{i1} + \sum_{\ell}\gamma_\ell \mathbf{1}(L_i=\ell) + \varepsilon_i", 9.6)
    eq4 = render_equation_b64(r"\mathcal{L}(\theta) = \frac{1}{n}\sum_{i=1}^{n}\left(G_i - \mathbf{x}_i^{\top}\theta\right)^2", 10.5)

    fig2_b64 = img_b64(FIG_DIR / "fig3_feedback_score_gain.png")
    fig3_b64 = img_b64(FIG_DIR / "fig4_final_score_distribution.png")

    pipeline_svg = """
    <svg viewBox="0 0 360 66" width="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;margin:3px auto 2px auto;">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d3557"/>
        </marker>
      </defs>
      <rect x="2" y="8" width="76" height="48" rx="5" fill="#f1f5f9" stroke="#1d3557" stroke-width="1.2"/>
      <text x="40" y="24" text-anchor="middle" font-family="Times New Roman, serif" font-size="8.5" font-weight="bold">ProgFeed CSV</text>
      <text x="40" y="36" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.8">17,385 rows</text>
      <text x="40" y="47" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.5" fill="#334155">SHA-256 check</text>

      <line x1="79" y1="32" x2="92" y2="32" stroke="#1d3557" stroke-width="1.3" marker-end="url(#arr)"/>

      <rect x="94" y="8" width="78" height="48" rx="5" fill="#f1f5f9" stroke="#1d3557" stroke-width="1.2"/>
      <text x="133" y="24" text-anchor="middle" font-family="Times New Roman, serif" font-size="8.5" font-weight="bold">Submissions</text>
      <text x="133" y="36" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.8">6,693 runs</text>
      <text x="133" y="47" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.5" fill="#334155">Eq. (1) scoring</text>

      <line x1="173" y1="32" x2="186" y2="32" stroke="#1d3557" stroke-width="1.3" marker-end="url(#arr)"/>

      <rect x="188" y="8" width="78" height="48" rx="5" fill="#f1f5f9" stroke="#1d3557" stroke-width="1.2"/>
      <text x="227" y="24" text-anchor="middle" font-family="Times New Roman, serif" font-size="8.5" font-weight="bold">Student–Lab</text>
      <text x="227" y="36" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.8">803 units (4 labs)</text>
      <text x="227" y="47" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.5" fill="#334155">280 failed first</text>

      <line x1="267" y1="32" x2="280" y2="32" stroke="#1d3557" stroke-width="1.3" marker-end="url(#arr)"/>

      <rect x="282" y="8" width="76" height="48" rx="5" fill="#e8f0fe" stroke="#1d3557" stroke-width="1.2"/>
      <text x="320" y="24" text-anchor="middle" font-family="Times New Roman, serif" font-size="8.5" font-weight="bold">Cluster Infer.</text>
      <text x="320" y="36" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.8">Bootstrap + Holm</text>
      <text x="320" y="47" text-anchor="middle" font-family="Times New Roman, serif" font-size="7.5" fill="#334155">ANCOVA Eq. (3)</text>
    </svg>
    """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>LLM-Generated Feedback and Short-Term Programming Outcomes</title>
<style>
  @page {{
    size: letter;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
  }}
  body {{
    margin: 0;
    padding: 0;
    font-family: "Times New Roman", Times, Georgia, serif;
    color: #000;
    background: #fff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page {{
    width: 8.5in;
    height: 11.0in;
    padding: 0.48in 0.52in 0.48in 0.52in;
    position: relative;
    page-break-after: always;
    overflow: hidden;
  }}
  .page:last-child {{
    page-break-after: auto;
  }}
  .title-block {{
    text-align: center;
    margin-bottom: 8px;
  }}
  .paper-title {{
    font-size: 16.5pt;
    font-weight: bold;
    line-height: 1.14;
    margin: 0 0 4px 0;
  }}
  .authors {{
    font-size: 10.0pt;
    margin: 0 0 1px 0;
  }}
  .affil {{
    font-size: 8.4pt;
    font-style: italic;
    color: #222;
    margin: 0;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    column-gap: 0.22in;
    align-items: start;
  }}
  .col {{
    font-size: 8.70pt;
    line-height: 1.15;
    text-align: justify;
    hyphens: auto;
  }}
  p {{
    margin: 0 0 3.5px 0;
    text-indent: 1em;
  }}
  p.noindent {{
    text-indent: 0;
  }}
  .abstract {{
    font-size: 8.15pt;
    line-height: 1.13;
    text-indent: 0;
    margin-bottom: 3.5px;
  }}
  .keywords {{
    font-size: 8.1pt;
    line-height: 1.14;
    text-indent: 0;
    margin-bottom: 6px;
  }}
  h2 {{
    font-size: 9.4pt;
    font-weight: normal;
    text-transform: uppercase;
    text-align: center;
    letter-spacing: 0.3px;
    margin: 6.5px 0 3.5px 0;
  }}
  h3 {{
    font-size: 9.0pt;
    font-weight: normal;
    font-style: italic;
    text-align: left;
    margin: 5px 0 2.5px 0;
  }}
  ul {{
    margin: 1.5px 0 4.5px 0;
    padding-left: 13px;
  }}
  li {{
    margin-bottom: 1.8px;
    text-align: justify;
  }}
  .eq-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 4.5px 0 5px 0;
  }}
  .eq-img-wrap {{
    flex: 1;
    text-align: center;
  }}
  .eq-img-wrap img {{
    max-width: 96%;
    height: auto;
    vertical-align: middle;
  }}
  .eq-num {{
    font-size: 9.2pt;
    padding-left: 5px;
    white-space: nowrap;
  }}
  .fig-box {{
    margin: 6px 0 6px 0;
    text-align: center;
  }}
  .fig-box.full {{
    margin: 2px 0 8px 0;
  }}
  .fig-box img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  .caption {{
    font-size: 8.1pt;
    line-height: 1.18;
    text-align: justify;
    margin-top: 3px;
    color: #111;
  }}
  .table-wrap {{
    margin: 5px 0 7px 0;
  }}
  .table-wrap.full {{
    margin: 0 0 8px 0;
  }}
  .tab-cap {{
    font-size: 8.1pt;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 0.2px;
    margin-bottom: 3px;
    line-height: 1.15;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.75pt;
    line-height: 1.18;
  }}
  table.compact {{
    font-size: 7.45pt;
  }}
  th {{
    border-top: 1.3px solid #000;
    border-bottom: 0.8px solid #000;
    padding: 3px 3px;
    font-weight: bold;
    text-align: left;
  }}
  td {{
    padding: 2.6px 3px;
    vertical-align: top;
  }}
  tr.mid-rule td {{
    border-top: 0.6px solid #777;
  }}
  tbody tr:last-child td {{
    border-bottom: 1.3px solid #000;
  }}
  .num {{
    text-align: right;
    white-space: nowrap;
  }}
  .ctr {{
    text-align: center;
    white-space: nowrap;
  }}
  .mono {{
    font-family: "Courier New", Courier, monospace;
    font-size: 8.4pt;
  }}
  .refs {{
    font-size: 7.85pt;
    line-height: 1.19;
    text-align: left;
  }}
  .ref-item {{
    padding-left: 19px;
    text-indent: -19px;
    margin-bottom: 3.2px;
    text-align: justify;
  }}
  .page.p1 .col {{
    font-size: 8.50pt;
    line-height: 1.135;
  }}
  .page.p1 .abstract {{
    font-size: 8.0pt;
    line-height: 1.12;
  }}
  .page.p1 .keywords {{
    font-size: 7.9pt;
    line-height: 1.12;
    margin-bottom: 4px;
  }}
  .page.p1 p {{
    margin-bottom: 3.4px;
  }}
  .page.p1 table.compact td, .page.p1 table.compact th {{
    padding: 2.0px 3px;
  }}
  .page.p1 .table-wrap {{
    margin: 3px 0 4px 0;
  }}
  .page.p1 .eq-row {{
    margin: 3px 0 3.5px 0;
  }}
  .page.p1 .fig-box {{
    margin: 3px 0 2px 0;
  }}
  .footer-page {{
    position: absolute;
    bottom: 0.22in;
    left: 0.52in;
    right: 0.52in;
    display: flex;
    justify-content: space-between;
    font-size: 7.4pt;
    color: #555;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page p1">
  <div class="title-block">
    <div class="paper-title">LLM-Generated Feedback and Short-Term Programming Outcomes:<br/>A Cluster-Adjusted Reanalysis of ProgFeed</div>
    <div class="authors">Adi Irgimbayev and Alan Shmyrin</div>
    <div class="affil">School of Digital Technologies, Narxoz University, Almaty, Kazakhstan &mdash; adi.irgimbayev@narxoz.kz, alanshmyrinsource@gmail.com</div>
  </div>

  <div class="two-col">
    <!-- Page 1 Left Column -->
    <div class="col">
      <p class="abstract"><b><i>Abstract</i>&mdash;Large language model (LLM) feedback is increasingly deployed in introductory programming courses, yet authentic classroom evidence comparing feedback formats while accounting for ceiling effects, baseline headroom, and within-student clustering remains limited. We present a reproducible, cluster-adjusted reanalysis of ProgFeed, a de-identified introductory Python dataset containing 17,385 graded-test rows, 6,693 submissions, and 215 consenting students. Across the four randomized intervention labs (labs 05, 06, 07, and 09; 803 student&ndash;lab units from 211 students; 280 initially failing units), we evaluate assigned natural-language hints (<span class="mono">nl</span>), test-case hints (<span class="mono">tc</span>), and no-feedback control using student-cluster bootstrap pairwise contrasts (5,000 draws; Holm-adjusted), cluster-robust ANCOVA controlling for lab fixed effects and baseline first-attempt scores, and per-protocol sensitivity checks. Our primary contrast (<span class="mono">nl</span> vs. no feedback) is non-significant after multiplicity and headroom adjustment: raw score gain (+3.96 pp, 95% CI [&minus;5.87, 13.32], <i>p</i> = 0.427) vanishes in ANCOVA (&beta;<sub>nl</sub> = &minus;0.75 pp, <i>p</i> = 0.768; Hake gain 0.91&ndash;0.94), and the submission reduction (&Delta; = &minus;0.49 attempts, nominal <i>p</i> = 0.046) does not survive Holm correction (<i>p</i> = 0.092). As a secondary finding, only <span class="mono">nl</span> vs. <span class="mono">tc</span> survives Holm adjustment (&Delta; = &minus;0.72 attempts, 95% CI [&minus;1.29, &minus;0.18], Holm <i>p</i> = 0.022, Hedges&rsquo; <i>g</i> = &minus;0.39), alongside lower descriptive median time (5.7 vs. 10.4&ndash;13.8 min). These exploratory signals reflect short-term assisted debugging rather than critical thinking or durable retention.</b></p>

      <p class="keywords"><b><i>Index Terms</i>&mdash;LLM-generated feedback, programming education, formative feedback, learning analytics, autograding.</b></p>

      <h2>I. Introduction</h2>
      <p class="noindent">Large language models (LLMs) can generate code, explanations, and debugging hints, reshaping how novice programmers recover from errors. Early evaluations of Codex and GitHub Copilot showed that LLMs solve many introductory programming exercises, prompting concerns about over-reliance and assessment validity [1]&ndash;[3]. Subsequent controlled classroom studies reported mixed learning results: LLM access can aid short-term completion and comprehension under structured guidance, whereas unrestricted chatbot usage does not reliably improve unaided post-task performance [4]&ndash;[6].</p>
      <p>Educational feedback theory emphasizes that feedback is not a uniform treatment; its effectiveness depends on informational specificity, timing, and whether it helps learners localize task-level knowledge gaps [8]&ndash;[10]. In computing education, automated platforms can return failing test cases or natural-language explanations [11], [12]. Recently, Heickal and Lan released the public ProgFeed classroom dataset comparing LLM-generated natural-language hints (<span class="mono">nl</span>), test-case hints (<span class="mono">tc</span>), and no-feedback control [7], [13]. However, a key analytical gap remains: when students can resubmit repeatedly until passing, severe ceiling effects compress final-score differences, and raw score gains depend mechanically on baseline first-attempt headroom and assignment difficulty.</p>
      <p>We ask: <i>among initially failing student&ndash;lab units in the four randomized ProgFeed labs, how do assigned <span class="mono">nl</span> hints, <span class="mono">tc</span> hints, and no feedback compare on (i) baseline-adjusted score gains and (ii) debugging efficiency (attempts and time to full credit)?</i> We specify formal hypotheses with <span class="mono">nl</span> vs. no feedback as the primary contrast (<i>H</i><sub>0</sub>: &Delta; = 0; <i>H</i><sub>1</sub>: &Delta; &ne; 0) and <span class="mono">tc</span> vs. no feedback and <span class="mono">nl</span> vs. <span class="mono">tc</span> as Holm-adjusted secondary contrasts.</p>
      <p>Extending the original ProgFeed workshop study [7], this paper makes four contributions:</p>
      <ul>
        <li>A SHA-256-verified, reproducible student&ndash;lab aggregation pipeline from raw test rows to cluster-adjusted inference.</li>
        <li>An explicit randomization balance, delivery-rate, attrition, and intention-to-treat (ITT) versus per-protocol audit.</li>
        <li>Formal student-cluster bootstrap pairwise contrasts and lab-FE/first-score ANCOVA models proving that raw score-gain differences are explained by baseline headroom and ceiling effects.</li>
        <li>Secondary efficiency analysis showing that while the primary <span class="mono">nl</span> vs. control contrast is non-significant after Holm correction, <span class="mono">nl</span> hints are associated with fewer submissions than <span class="mono">tc</span> hints despite near-identical final scores.</li>
      </ul>
      <p>Section II formalizes the dataset, equations, and estimation protocol; Section III presents empirical findings and discussion; Section IV details structured threats to validity and conclusions.</p>
    </div>

    <!-- Page 1 Right Column -->
    <div class="col">
      <h2>II. Methodology</h2>
      <h3>A. Dataset, Randomization, and Reproducibility</h3>
      <p class="noindent">ProgFeed [7], [13] contains 17,385 graded-test rows across 6,693 submissions from 215 consenting students in an introductory Python course (CC BY 4.0). Auditing the complete lab schedule confirms why exactly four labs are included: <span class="mono">lab00</span>, <span class="mono">lab01</span>, <span class="mono">lab10</span>, <span class="mono">lab11</span>, and all pre-labs assigned every student to no feedback; <span class="mono">lab02</span> assigned all students to <span class="mono">tc</span>; and <span class="mono">lab03</span> assigned all students to <span class="mono">nl</span>. Only <span class="mono">lab05</span>, <span class="mono">lab06</span>, <span class="mono">lab07</span>, and <span class="mono">lab09</span> randomized students across all three arms.</p>
      <p>Randomization occurred at the <i>student&ndash;lab</i> level in a within-student crossover design: across the 211 consenting students active in labs 05&ndash;09 (803 student&ndash;lab units), 191 students (90.5%) experienced all three arms, 18 experienced two arms, and 2 experienced one arm. To preserve randomization integrity, assigned arm (<i>A<sub>i</sub></i>) is tracked separately from actual hint delivery (<i>D<sub>i</sub></i>), because the platform generated hints only after failing attempts. Table I documents the analysis protocol and runtime environment; raw student records are excluded from Git and fetched locally with SHA-256 verification. (A supplementary local ETL scalability benchmark comparing Python row loops vs. <span class="mono">pandas groupby</span> across 100&ndash;17,385 rows&mdash;achieving 6.41&times; speedup at 17,385 rows&mdash;is archived in the repository to keep this manuscript focused on the primary classroom study.)</p>

      <div class="table-wrap">
        <div class="tab-cap">Table I<br/>Reproducible Analysis Protocol and Runtime Environment</div>
        <table class="compact">
          <thead><tr><th style="width:34%;">Parameter</th><th>Specification</th></tr></thead>
          <tbody>
            <tr><td>Dataset</td><td>ProgFeed [13]; CC BY 4.0; SHA-256 verified</td></tr>
            <tr><td>Randomized labs</td><td><span class="mono">lab05</span>, <span class="mono">lab06</span>, <span class="mono">lab07</span>, <span class="mono">lab09</span> (<i>N</i> = 803 units)</td></tr>
            <tr><td>Randomization unit</td><td>Student&ndash;lab crossover (211 students; 90.5% in 3 arms)</td></tr>
            <tr><td>Primary contrast</td><td><span class="mono">nl</span> vs. no feedback (<i>H</i><sub>0</sub>: &Delta; = 0; Holm on 3 pairs)</td></tr>
            <tr><td>Resampling</td><td>5,000 student-cluster bootstrap draws; seed = 42</td></tr>
            <tr><td>Exposure audit</td><td>ITT primary; Per-Protocol (<i>D<sub>i</sub></i> = 1) sensitivity</td></tr>
            <tr><td>Environment</td><td>Win 11, Python 3.13.13, pandas 3.0.2, statsmodels 0.15</td></tr>
            <tr><td>Code repository</td><td>github.com/adiirgimbayevv/Methods_Adi_Alan</td></tr>
          </tbody>
        </table>
      </div>

      <h3>B. Aggregation Pipeline and Mathematical Formulation</h3>
      <p class="noindent">Fig. 1 shows the processing pipeline. Let <i>i</i> index a student&ndash;lab unit, <i>t</i> &isin; {{1,&hellip;,<i>T<sub>i</sub></i>}} chronological submission order, and <i>j</i> a graded test row with earned points <i>s<sub>ijt</sub></i> and maximum points <i>m<sub>ijt</sub></i>. Submission score <i>Y<sub>it</sub></i> is defined in Eq. (1):</p>

      <div class="eq-row">
        <div class="eq-img-wrap"><img src="data:image/png;base64,{eq1}" style="height:31px;" alt="Eq 1"/></div>
        <div class="eq-num">(1)</div>
      </div>

      <p class="noindent">A unit is <i>initially failing</i> when <i>Y</i><sub><i>i</i>1</sub> &lt; 99.999%, <i>retried</i> when <i>T<sub>i</sub></i> &gt; 1, and reaches <i>eventual full credit</i> when max<sub><i>t</i></sub> <i>Y<sub>it</sub></i> &ge; 99.999%. For initially failing units, raw score gain <i>G<sub>i</sub></i> and Hake normalized gain <i>g<sub>i</sub></i> (normalizing by available headroom) are defined in Eq. (2):</p>

      <div class="eq-row">
        <div class="eq-img-wrap"><img src="data:image/png;base64,{eq2}" style="height:28px;" alt="Eq 2"/></div>
        <div class="eq-num">(2)</div>
      </div>

      <p class="noindent">Because near-ceiling completion compresses <i>G<sub>i</sub></i>, we also measure debugging efficiency among units reaching full credit via <i>attempts to full credit</i> <i>K<sub>i</sub></i> = min{{<i>t</i> : <i>Y<sub>it</sub></i> &ge; 99.999%}} and elapsed <i>time to full credit</i> (minutes from <i>t</i> = 1 to <i>t</i> = <i>K<sub>i</sub></i>).</p>

      <div class="fig-box">
        {pipeline_svg}
        <div class="caption">Fig. 1. Reproducible analysis pipeline from raw graded-test rows to student-cluster bootstrap contrasts and cluster-robust ANCOVA inference.</div>
      </div>
    </div>
  </div>
  <div class="footer-page"><span>LLM-Generated Feedback and Short-Term Programming Outcomes (ProgFeed Reanalysis)</span><span>1</span></div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page">
  <div class="table-wrap full">
    <div class="tab-cap">Table II &mdash; Randomization Balance, Delivery, Attrition, and Per-Arm Outcomes in Labs 05, 06, 07, and 09 (<i>N</i> = 803 Student&ndash;Lab Units)</div>
    <table class="compact">
      <thead>
        <tr>
          <th>Assigned arm</th>
          <th class="num">Units (<i>N</i>)</th>
          <th class="num">Failed first <i>n</i> (%)</th>
          <th class="num">First score (SD)</th>
          <th class="num">Delivered <i>n</i> (%)</th>
          <th class="num">No-retry <i>n</i> (%)</th>
          <th class="num">Full credit <i>n</i>/<i>N</i> (%)</th>
          <th class="ctr">Raw gain [95% CI], pp</th>
          <th class="num">Hake gain</th>
          <th class="ctr">Attempts [med. min]</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>No feedback</td>
          <td class="num">271</td>
          <td class="num">93 (34.3%)</td>
          <td class="num">30.9 (29.9)</td>
          <td class="num">0 (0.0%)</td>
          <td class="num">2 (2.2%)</td>
          <td class="num">85/93 (91.4%)</td>
          <td class="ctr">64.6 [58.5, 70.5]</td>
          <td class="num">0.939</td>
          <td class="ctr">3.48 [10.4]</td>
        </tr>
        <tr>
          <td>Test-case (<span class="mono">tc</span>)</td>
          <td class="num">268</td>
          <td class="num">91 (34.0%)</td>
          <td class="num">30.4 (29.0)</td>
          <td class="num">64 (70.3%)</td>
          <td class="num">4 (4.4%)</td>
          <td class="num">82/91 (90.1%)</td>
          <td class="ctr">63.2 [56.2, 70.4]</td>
          <td class="num">0.907</td>
          <td class="ctr">3.71 [13.8]</td>
        </tr>
        <tr>
          <td><b>Nat.-lang. (<span class="mono">nl</span>)</b></td>
          <td class="num">264</td>
          <td class="num">96 (36.4%)</td>
          <td class="num">25.9 (29.9)</td>
          <td class="num">78 (81.2%)</td>
          <td class="num">3 (3.1%)</td>
          <td class="num"><b>89/96 (92.7%)</b></td>
          <td class="ctr"><b>68.5 [61.5, 74.8]</b></td>
          <td class="num">0.932</td>
          <td class="ctr"><b>2.99 [5.7]</b></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="table-wrap full">
    <div class="tab-cap">Table III &mdash; Formal Between-Arm Contrasts (Student-Cluster Bootstrap, 5,000 Draws) and Cluster-Robust ANCOVA OLS Models</div>
    <table class="compact">
      <thead>
        <tr>
          <th>Outcome / Model</th>
          <th>Analysis set</th>
          <th>Contrast</th>
          <th class="num">Estimate</th>
          <th class="ctr">95% Cluster CI</th>
          <th class="num">Raw <i>p</i></th>
          <th class="num">Holm <i>p</i></th>
          <th class="num">Hedges&rsquo; <i>g</i></th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Raw score gain (pp)</td>
          <td>ITT (<i>n</i> = 280)</td>
          <td><span class="mono">nl</span> vs. None (primary)</td>
          <td class="num">+3.96</td>
          <td class="ctr">[&minus;5.87, +13.32]</td>
          <td class="num">0.427</td>
          <td class="num">0.854</td>
          <td class="num">+0.12</td>
        </tr>
        <tr>
          <td>Raw score gain (pp)</td>
          <td>ITT (<i>n</i> = 280)</td>
          <td><span class="mono">tc</span> vs. None</td>
          <td class="num">&minus;1.37</td>
          <td class="ctr">[&minus;10.51, +7.88]</td>
          <td class="num">0.788</td>
          <td class="num">0.854</td>
          <td class="num">&minus;0.04</td>
        </tr>
        <tr>
          <td>Raw score gain (pp)</td>
          <td>ITT (<i>n</i> = 280)</td>
          <td><span class="mono">nl</span> vs. <span class="mono">tc</span></td>
          <td class="num">+5.32</td>
          <td class="ctr">[&minus;4.33, +15.17]</td>
          <td class="num">0.285</td>
          <td class="num">0.854</td>
          <td class="num">+0.15</td>
        </tr>
        <tr class="mid-rule">
          <td>ANCOVA gain (Eq. (3), <i>R</i><sup>2</sup> = 0.654)</td>
          <td>ITT (157 clusters)</td>
          <td><span class="mono">nl</span> vs. None (&beta;<sub>nl</sub>)</td>
          <td class="num">&minus;0.75</td>
          <td class="ctr">[&minus;5.71, +4.22]</td>
          <td class="num">0.768</td>
          <td class="num">&mdash;</td>
          <td class="num">&mdash;</td>
        </tr>
        <tr>
          <td>ANCOVA gain (Eq. (3), <i>R</i><sup>2</sup> = 0.654)</td>
          <td>ITT (157 clusters)</td>
          <td><span class="mono">tc</span> vs. None (&beta;<sub>tc</sub>)</td>
          <td class="num">&minus;1.82</td>
          <td class="ctr">[&minus;7.71, +4.08]</td>
          <td class="num">0.546</td>
          <td class="num">&mdash;</td>
          <td class="num">&mdash;</td>
        </tr>
        <tr>
          <td>ANCOVA gain (<i>R</i><sup>2</sup> = 0.739, delivered)</td>
          <td>Per-Protocol (<i>n</i> = 235)</td>
          <td><span class="mono">nl</span> vs. None (&beta;<sub>nl</sub>)</td>
          <td class="num">+2.81</td>
          <td class="ctr">[&minus;1.14, +6.77]</td>
          <td class="num">0.163</td>
          <td class="num">&mdash;</td>
          <td class="num">&mdash;</td>
        </tr>
        <tr>
          <td>Hake normalized gain</td>
          <td>ITT (<i>n</i> = 280)</td>
          <td><span class="mono">nl</span> vs. None (primary)</td>
          <td class="num">&minus;0.007</td>
          <td class="ctr">[&minus;0.075, +0.059]</td>
          <td class="num">0.861</td>
          <td class="num">1.000</td>
          <td class="num">&minus;0.03</td>
        </tr>
        <tr class="mid-rule">
          <td>Attempts to full credit</td>
          <td>ITT solved (<i>n</i> = 256)</td>
          <td><span class="mono">nl</span> vs. None (primary)</td>
          <td class="num">&minus;0.49</td>
          <td class="ctr">[&minus;1.05, &minus;0.01]</td>
          <td class="num">0.046</td>
          <td class="num">0.092</td>
          <td class="num">&minus;0.30</td>
        </tr>
        <tr>
          <td>Attempts to full credit</td>
          <td>ITT solved (<i>n</i> = 256)</td>
          <td><span class="mono">tc</span> vs. None</td>
          <td class="num">+0.22</td>
          <td class="ctr">[&minus;0.41, +0.83]</td>
          <td class="num">0.471</td>
          <td class="num">0.471</td>
          <td class="num">+0.10</td>
        </tr>
        <tr>
          <td><b>Attempts to full credit</b></td>
          <td><b>ITT solved (<i>n</i> = 256)</b></td>
          <td><b><span class="mono">nl</span> vs. <span class="mono">tc</span> (secondary)</b></td>
          <td class="num"><b>&minus;0.72</b></td>
          <td class="ctr"><b>[&minus;1.29, &minus;0.18]</b></td>
          <td class="num"><b>0.007</b></td>
          <td class="num"><b>0.022</b></td>
          <td class="num"><b>&minus;0.39</b></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="two-col">
    <!-- Page 2 Left Column -->
    <div class="col">
      <h3>C. Cluster-Adjusted Estimation and Hypothesis Testing</h3>
      <p class="noindent">To test whether between-arm differences exceed sampling noise while preserving within-student crossover correlation, we compute pairwise differences &Delta;<sub><i>a,b</i></sub> = <i>M&#772;<sub>a</sub></i> &minus; <i>M&#772;<sub>b</sub></i> by resampling unique student IDs with replacement (<i>B</i> = 5,000, seed = 42) across the combined two-arm pool, keeping all of each sampled student&rsquo;s lab records intact. We report two-sided student-cluster bootstrap percentile 95% CIs, two-sided <i>p</i>-values, Holm&ndash;Bonferroni adjusted <i>p</i>-values across the three pairwise contrasts per outcome, and small-sample bias-corrected effect sizes (Hedges&rsquo; <i>g</i>).</p>
      <p>To adjust for lab difficulty and baseline headroom simultaneously, we fit the cluster-robust ANCOVA OLS model in Eq. (3), minimizing the empirical squared-error objective in Eq. (4) with standard errors clustered by student ID (157 unique student clusters):</p>

      <div class="eq-row">
        <div class="eq-img-wrap"><img src="data:image/png;base64,{eq3}" style="height:26px;" alt="Eq 3"/></div>
        <div class="eq-num">(3)</div>
      </div>
      <div class="eq-row">
        <div class="eq-img-wrap"><img src="data:image/png;base64,{eq4}" style="height:30px;" alt="Eq 4"/></div>
        <div class="eq-num">(4)</div>
      </div>

      <p class="noindent">where <i>L<sub>i</sub></i> &isin; {{<span class="mono">lab05</span>, <span class="mono">lab06</span>, <span class="mono">lab07</span>, <span class="mono">lab09</span>}} denotes lab fixed effects and <i>A<sub>i</sub></i> = 0 (no feedback) is the reference baseline. Controlling for <i>Y</i><sub><i>i</i>1</sub> yields mathematically identical treatment coefficients &beta;<sub>tc</sub>, &beta;<sub>nl</sub> whether modeling score gain <i>G<sub>i</sub></i> or final score <i>Y<sub>iT<sub>i</sub></sub></i>. We also estimate a per-protocol sensitivity model restricting treatment arms to units where hint text was actually delivered (<i>D<sub>i</sub></i> = 1, <i>n</i> = 235, 137 clusters).</p>

      <h2>III. Results and Discussion</h2>
      <h3>A. Randomization Balance, Delivery, Attrition, and Ceiling Effects</h3>
      <p class="noindent">Table II summarizes randomization balance, attrition, actual feedback delivery, and per-arm outcomes across all 803 student&ndash;lab units and the 280 initially failing units. Randomization balance is well supported: initial failure shares are nearly identical across arms (34.3%, 34.0%, and 36.4%; &chi;<sup>2</sup> = 0.39, <i>p</i> = 0.821), and baseline first-attempt scores among failing units do not differ significantly (ANOVA <i>F</i> = 0.81, <i>p</i> = 0.447), although the <span class="mono">nl</span> arm starts 5.0 percentage points (pp) lower on average (25.9 vs. 30.9), creating mechanically larger headroom for raw gain.</p>
    </div>

    <!-- Page 2 Right Column -->
    <div class="col">
      <p class="noindent">Table II also quantifies two operational realities raised by classroom deployment. First, non-retry attrition is low across arms: 2/93 (2.2%) under no feedback, 4/91 (4.4%) under <span class="mono">tc</span>, and 3/96 (3.1%) under <span class="mono">nl</span>. Second, assigned arm differs from actual hint exposure even among initially failing units: hint text was delivered in 64/91 (70.3%) of <span class="mono">tc</span> failures and 78/96 (81.2%) of <span class="mono">nl</span> failures (0/93 in control). Nearly all failing units eventually reach 100% credit: 85/93 (91.4%) under no feedback, 82/91 (90.1%) under <span class="mono">tc</span>, and 89/96 (92.7%) under <span class="mono">nl</span>.</p>

      <h3>B. Between-Arm Inference: Null Primary Gains vs. Secondary Efficiency Signal</h3>
      <p class="noindent">Table III reports formal pairwise student-cluster bootstrap contrasts and cluster-robust ANCOVA regressions, visualized in Fig. 2 and Fig. 3. Two distinct empirical patterns emerge:</p>
      <p><b>1) Score-gain differences are null once headroom is controlled:</b> Although unadjusted mean score gain is numerically highest under <span class="mono">nl</span> (+3.96 pp vs. control; +5.32 pp vs. <span class="mono">tc</span>), all three pairwise bootstrap 95% CIs cross zero (<i>p</i> &ge; 0.285, Holm <i>p</i> = 0.854, |<i>g</i>| &le; 0.15). Controlling for lab fixed effects alone (Model M2, <i>R</i><sup>2</sup> = 0.229) shrinks the <span class="mono">nl</span> coefficient to +1.74 pp (<i>p</i> = 0.689). Adding baseline first-attempt score in Eq. (3) raises explained variance from <i>R</i><sup>2</sup> = 0.005 to <i>R</i><sup>2</sup> = 0.654 (baseline slope &beta;&#770;<sub>1</sub> = &minus;0.885, <i>p</i> &lt; 0.001) and eliminates the apparent <span class="mono">nl</span> score advantage (&beta;&#770;<sub>nl</sub> = &minus;0.75 pp, 95% CI [&minus;5.71, +4.22], <i>p</i> = 0.768; Fig. 2a). Hake normalized gains are likewise virtually identical across arms (0.939, 0.907, 0.932; <i>p</i> &ge; 0.447). In per-protocol sensitivity analysis restricting to delivered hints (<i>n</i> = 235), <span class="mono">nl</span> vs. <span class="mono">tc</span> shows a larger unadjusted gap (+10.54 pp, raw <i>p</i> = 0.043, Holm <i>p</i> = 0.128, <i>g</i> = 0.32), while ANCOVA vs. control remains non-significant (+2.81 pp, <i>p</i> = 0.163).</p>
      <p><b>2) Secondary efficiency signal (<span class="mono">nl</span> vs. <span class="mono">tc</span> attempts):</b> Fig. 3a confirms why final scores lack discriminative power: more than 90% of initially failing units persist until reaching 100% credit, creating an extreme ceiling effect. On debugging efficiency (Fig. 2b and Fig. 3b), students assigned to <span class="mono">nl</span> average 2.99 submissions (median 5.7 min, IQR 9.1 min), compared with 3.48 submissions (10.4 min, IQR 26.3 min) under no feedback and 3.71 submissions (13.8 min, IQR 47.5 min) under <span class="mono">tc</span>.</p>
    </div>
  </div>
  <div class="footer-page"><span>LLM-Generated Feedback and Short-Term Programming Outcomes (ProgFeed Reanalysis)</span><span>2</span></div>
</div>

<!-- ==================== PAGE 3 ==================== -->
<div class="page">
  <div class="fig-box full">
    <img src="data:image/png;base64,{fig2_b64}" style="width:88%;" alt="Fig 2"/>
    <div class="caption">Fig. 2. Between-arm inference across the four randomized ProgFeed labs: (a) pairwise score-gain differences (percentage points) with 95% student-cluster CIs comparing unadjusted ITT against lab-FE + first-score ANCOVA (Eq. (3)); (b) mean submissions to full credit with 95% student-cluster bootstrap CIs, sample sizes, median resolution times, and pairwise significance brackets.</div>
  </div>

  <div class="fig-box full">
    <img src="data:image/png;base64,{fig3_b64}" style="width:88%;" alt="Fig 3"/>
    <div class="caption">Fig. 3. Ceiling effects and debugging efficiency trajectories among initially failing student&ndash;lab units (<i>n</i> = 280): (a) stacked final-outcome breakdown showing 90.1&ndash;92.7% saturation at full credit; (b) empirical CDF of submissions required to reach 100% credit, illustrating faster error resolution under natural-language hints.</div>
  </div>

  <div class="two-col" style="margin-top:4px;">
    <!-- Page 3 Left Column -->
    <div class="col">
      <p class="noindent">Critically, as shown in Table III and Fig. 2b, the <i>primary</i> <span class="mono">nl</span> vs. no-feedback reduction (&minus;0.49 submissions, 95% CI [&minus;1.05, &minus;0.01], nominal <i>p</i> = 0.046, <i>g</i> = &minus;0.30) does <i>not</i> survive Holm multiplicity correction (Holm <i>p</i> = 0.092). Only the <i>secondary</i> <span class="mono">nl</span> vs. <span class="mono">tc</span> reduction of &minus;0.72 submissions remains statistically significant after Holm adjustment (95% CI [&minus;1.29, &minus;0.18], raw <i>p</i> = 0.007, Holm <i>p</i> = 0.022, Hedges&rsquo; <i>g</i> = &minus;0.39). Descriptively, the ECDF in Fig. 3b shows that by submission 4, 91.0% of solved <span class="mono">nl</span> units reach 100% credit compared with 78.8% under no feedback and 76.8% under <span class="mono">tc</span>; by submission 5, <span class="mono">nl</span> reaches 97.8% versus 87.1% and 82.9%.</p>
      <p><b>Pedagogical Interpretation:</b> These findings align with formative feedback theory [8]&ndash;[10] and prior CS1 LLM studies [4]&ndash;[6], [11], [12]. Natural-language explanations explicitly direct novices toward conceptual or logical fault locations, whereas raw failing test cases only expose input&ndash;output violations, requiring students to diagnose the underlying bug themselves&mdash;sometimes prompting extra trial-and-error cycles (3.71 vs. 3.48 attempts, median 13.8 vs. 10.4 min). Crucially, however, our results also echo prior warnings [4]&ndash;[7] that assisted debugging speed during a lab is distinct from independent conceptual mastery.</p>
    </div>

    <!-- Page 3 Right Column -->
    <div class="col">
      <p class="noindent"><b>Methodological Trade-Offs and Relation to Source Study:</b> Whereas the original ProgFeed workshop paper [7] introduced the classroom intervention and analyzed overall platform outcomes, our reanalysis isolates the methodological mechanics behind autograder metrics. Specifically, we quantify two trade-offs critical for educational AI evaluations: (i) unlimited-retry grading creates a 90&ndash;93% ceiling that hides efficiency gains behind null final-score contrasts unless submission counts and resolution times are modeled; and (ii) conditioning on baseline headroom without ANCOVA adjustment can misattribute a 5.0-pp starting-score imbalance to a treatment effect (+3.96 pp unadjusted vs. &minus;0.75 pp adjusted). Finally, in our supplementary repository benchmark on the full 17,385 ProgFeed rows, vectorized <span class="mono">pandas groupby</span> trades a ~2.9 ms fixed setup cost (slower below 2,000 rows) for a 6.41&times; median speedup (95% CI [6.33&times;, 6.72&times;]) at full dataset scale, guiding lightweight classroom analytics pipelines.</p>

      <h2>IV. Limitations, Threats to Validity, and Conclusion</h2>
      <h3>A. Threats to Validity and Ethical Responsibility</h3>
      <p class="noindent"><b>Internal Validity:</b> Conditioning on initially failing units (<i>Y</i><sub><i>i</i>1</sub> &lt; 100%) can introduce post-treatment selection if students alter their first-attempt effort knowing hints exist, although baseline failure rates (&chi;<sup>2</sup> <i>p</i> = 0.821) and first-attempt scores (<i>p</i> = 0.447) are balanced across arms.</p>
    </div>
  </div>
  <div class="footer-page"><span>LLM-Generated Feedback and Short-Term Programming Outcomes (ProgFeed Reanalysis)</span><span>3</span></div>
</div>

<!-- ==================== PAGE 4 ==================== -->
<div class="page">
  <div class="two-col">
    <!-- Page 4 Left Column -->
    <div class="col">
      <p class="noindent">Non-retry attrition (2.2&ndash;4.4% across arms) and imperfect hint delivery among failures (70.3% <span class="mono">tc</span>, 81.2% <span class="mono">nl</span>) create gaps between assigned arms and actual exposure. Moreover, the public dataset does not uniformly rate hint factual accuracy, so occasional misleading or unhelpful LLM hints may attenuate observed <span class="mono">tc</span> or <span class="mono">nl</span> efficiency gains.</p>
      <p><b>Construct Validity:</b> Final autograder scores suffer from an extreme ceiling effect (90.1&ndash;92.7% at 100%, Fig. 3a), and the last observed submission represents a right-censored endpoint when students stop before achieving full credit. Crucially, ProgFeed contains no validated critical-thinking instrument, delayed retention exam, or unaided transfer problem. Consequently, the observed attempt and time reductions reflect short-term assisted debugging efficiency rather than durable independent learning or critical-thinking improvement.</p>
      <p><b>Statistical Conclusion Validity:</b> Although the dataset spans 803 randomized student&ndash;lab units, the initially failing subset contains modest per-arm sample sizes (<i>n</i> = 91&ndash;96; 280 total across 157 student clusters), limiting statistical power to detect small score differences (|<i>g</i>| &lt; 0.30). We mitigate false positives across the three pairwise contrasts per outcome via Holm&ndash;Bonferroni adjustment and address repeated student measurements through student-cluster bootstrap resampling and cluster-robust standard errors. However, student-level background covariates (e.g., baseline GPA, prior programming experience) are absent from the public release, preventing finer subgroup moderation analyses.</p>
      <p><b>External Validity and Ethical Responsibility:</b> Findings originate from four introductory Python labs in a single university course using one feedback interface and LLM family, and therefore should not be generalized to advanced courses, other programming languages, or unconstrained chatbot tools without replication. Ethically, all analyses exclusively process consenting, de-identified public records released under CC BY 4.0 [13]. To uphold student data privacy and academic integrity, raw student-level CSV records are strictly excluded from our public GitHub repository via <span class="mono">.gitignore</span> and fetched locally with cryptographic SHA-256 verification.</p>

      <h3>B. Conclusion and Future Work</h3>
      <p class="noindent">Within our experimental scope, unlimited-retry autograding induces severe ceiling effects (90&ndash;93%) that render primary score-gain differences null once lab fixed effects and baseline first-attempt scores are controlled via cluster-robust ANCOVA (<i>R</i><sup>2</sup> = 0.654; &beta;&#770;<sub>nl</sub> = &minus;0.75 pp, <i>p</i> = 0.768; Hake gain 0.91&ndash;0.94). On debugging efficiency, the primary <span class="mono">nl</span> vs. no-feedback contrast does not survive Holm adjustment (Holm <i>p</i> = 0.092), whereas a secondary comparison suggests <span class="mono">nl</span> hints reduce submissions relative to <span class="mono">tc</span> hints (&Delta; = &minus;0.72 attempts, 95% CI [&minus;1.29, &minus;0.18], Holm <i>p</i> = 0.022, Hedges&rsquo; <i>g</i> = &minus;0.39) alongside lower descriptive median resolution time (5.7 vs. 10.4&ndash;13.8 min).</p>
      <p>Future classroom experiments should pre-register both efficiency and learning endpoints, pair assisted lab logs with unaided post-tests and delayed transfer tasks, audit LLM hint correctness at the error event, and separate assigned arm from verified hint exposure. All download, analysis, regression, and visualization scripts are publicly archived for one-click reproduction.</p>
    </div>

    <!-- Page 4 Right Column -->
    <div class="col">
      <h2>References</h2>
      <div class="refs">
        <div class="ref-item">[1] J. Finnie-Ansley, P. Denny, B. A. Becker, A. Luxton-Reilly, and J. Prather, &ldquo;The robots are coming: Exploring the implications of OpenAI Codex on introductory programming,&rdquo; in <i>Proc. 24th Australasian Comput. Educ. Conf. (ACE)</i>, 2022, pp. 10&ndash;19, doi: 10.1145/3511861.3511863.</div>
        <div class="ref-item">[2] M. Wermelinger, &ldquo;Using GitHub Copilot to solve simple programming problems,&rdquo; in <i>Proc. 54th ACM Tech. Symp. Comput. Sci. Educ. (SIGCSE)</i>, 2023, pp. 172&ndash;178, doi: 10.1145/3545945.3569830.</div>
        <div class="ref-item">[3] B. A. Becker, P. Denny, J. Finnie-Ansley, A. Luxton-Reilly, J. Prather, and E. A. Santos, &ldquo;Programming is hard&mdash;or at least it used to be: Educational opportunities and challenges of AI code generation,&rdquo; in <i>Proc. 54th ACM Tech. Symp. Comput. Sci. Educ. (SIGCSE)</i>, 2023, pp. 500&ndash;506, doi: 10.1145/3545945.3569759.</div>
        <div class="ref-item">[4] M. Kazemitabaar, J. Chow, C. K. T. Ma, B. J. Ericson, D. Weintrop, and T. Grossman, &ldquo;Studying the effect of AI code generators on supporting novice learners in introductory programming,&rdquo; in <i>Proc. CHI Conf. Human Factors Comput. Syst.</i>, 2023, Art. 455, pp. 1&ndash;23, doi: 10.1145/3544548.3580919.</div>
        <div class="ref-item">[5] Y. Xue, H. Chen, G. R. Bai, R. Tairas, and Y. Huang, &ldquo;Does ChatGPT help with introductory programming? An experiment of students using ChatGPT in CS1,&rdquo; in <i>Proc. 46th Int. Conf. Softw. Eng.: Softw. Eng. Educ. Train. (ICSE-SEET)</i>, 2024, pp. 331&ndash;341, doi: 10.1145/3639474.3640076.</div>
        <div class="ref-item">[6] D. Sun, A. Boudouaia, C. Zhu, and Y. Li, &ldquo;Would ChatGPT-facilitated programming mode impact college students&rsquo; programming behaviors, performances, and perceptions?,&rdquo; <i>Int. J. Educ. Technol. High. Educ.</i>, vol. 21, Art. 14, 2024, doi: 10.1186/s41239-024-00446-5.</div>
        <div class="ref-item">[7] H. Heickal and A. Lan, &ldquo;A classroom study of LLM-generated feedback intervention in introductory programming,&rdquo; in <i>Proc. Impactful Responsible AI Syst. Educ. Workshop</i>, PMLR, vol. 339, pp. 12&ndash;21, 2026. [Online]. Available: https://proceedings.mlr.press/v339/heickal26a.html</div>
        <div class="ref-item">[8] J. Hattie and H. Timperley, &ldquo;The power of feedback,&rdquo; <i>Rev. Educ. Res.</i>, vol. 77, no. 1, pp. 81&ndash;112, 2007, doi: 10.3102/003465430298487.</div>
        <div class="ref-item">[9] V. J. Shute, &ldquo;Focus on formative feedback,&rdquo; <i>Rev. Educ. Res.</i>, vol. 78, no. 1, pp. 153&ndash;189, 2008, doi: 10.3102/0034654307313795.</div>
        <div class="ref-item">[10] B. Wisniewski, K. Zierer, and J. Hattie, &ldquo;The power of feedback revisited: A meta-analysis of educational feedback research,&rdquo; <i>Front. Psychol.</i>, vol. 10, Art. 3087, 2020, doi: 10.3389/fpsyg.2019.03087.</div>
        <div class="ref-item">[11] P. Denny, D. H. Smith, M. Fowler, J. Prather, B. A. Becker, and J. Leinonen, &ldquo;Explaining code with a purpose: An integrated approach for developing code comprehension and prompting skills,&rdquo; in <i>Proc. ACM Conf. Innov. Technol. Comput. Sci. Educ. (ITiCSE)</i>, 2024, pp. 283&ndash;289, doi: 10.1145/3649217.3653587.</div>
        <div class="ref-item">[12] K. Kuramitsu, Y. Obara, M. Sato, and M. Obara, &ldquo;KOGI: A seamless integration of ChatGPT into Jupyter environments for programming education,&rdquo; in <i>Proc. ACM SIGPLAN Int. Symp. SPLASH-E</i>, 2023, pp. 50&ndash;59, doi: 10.1145/3622780.3623648.</div>
        <div class="ref-item">[13] UMass ML4ED Lab, &ldquo;ProgFeed Public Dataset: Anonymized Classroom Submissions and LLM-Generated Feedback,&rdquo; GitHub Repository, CC BY 4.0, 2026. [Online]. Available: https://github.com/umass-ml4ed/progFeed-dataset-public</div>
      </div>
    </div>
  </div>
  <div class="footer-page"><span>LLM-Generated Feedback and Short-Term Programming Outcomes (ProgFeed Reanalysis)</span><span>4</span></div>
</div>

</body>
</html>
"""


def build() -> Path:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    html_content = build_html()
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "task4_ieee.html"
        html_path.write_text(html_content, encoding="utf-8")
        browser = find_browser()
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not OUT_PDF.exists():
            raise RuntimeError(f"Browser PDF build failed ({res.returncode}): {res.stderr}")
    print(f"Built Camera-Ready 4-page IEEE PDF -> {OUT_PDF.relative_to(ROOT)} ({OUT_PDF.stat().st_size:,} bytes)")
    return OUT_PDF


if __name__ == "__main__":
    build()
