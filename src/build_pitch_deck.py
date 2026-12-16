"""Build a clean, concise 4-slide (16:9) Pitch Deck PDF for the 5-Minute Final Defense.

Outputs: output/slides/Final_Pitch_Deck.pdf
Strictly adheres to the Final Exam 5-minute template:
  - Slide 1 (0:00-1:00, 60s): Title, Problem/Gap, RQ & Contributions
  - Slide 2 (1:00-2:30, 90s): System Architecture, Randomization & Methodology
  - Slide 3 (2:30-4:00, 90s): Empirical Results (Primary Null vs. Secondary Efficiency) & Trade-Offs
  - Slide 4 (4:00-5:00, 60s): Limitations, Ethics, Conclusions & Future Work
"""
from __future__ import annotations

import base64
import shutil
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "reports" / "figures"
PROC_DIR = ROOT / "data" / "processed"
OUT_PDF = ROOT / "output" / "slides" / "Final_Pitch_Deck.pdf"


def img_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def load_etl_speedup_label() -> str:
    metrics_csv = PROC_DIR / "metrics_summary.csv"
    if not metrics_csv.exists():
        return "7.20&times;"
    df = pd.read_csv(metrics_csv)
    max_load = df["load_level"].max()
    row = df[(df["load_level"] == max_load) & (df["variant"].str.contains("pandas", case=False))]
    if row.empty:
        return "7.20&times;"
    val = float(row["speedup_vs_baseline"].iloc[0])
    return f"{val:.2f}&times;"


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
    raise RuntimeError("No Chromium/Edge browser found for PDF slide rendering.")


def build_html() -> str:
    fig_main = img_b64(FIG_DIR / "fig3_feedback_score_gain.png")
    etl_speedup = load_etl_speedup_label()

    arch_svg = """
    <svg viewBox="0 0 980 140" width="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;">
      <defs>
        <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#1b3b6f"/>
        </marker>
      </defs>
      <!-- Box 1 -->
      <rect x="6" y="10" width="206" height="118" rx="12" fill="#f1f5f9" stroke="#1b3b6f" stroke-width="2.2"/>
      <rect x="6" y="10" width="206" height="32" rx="10" fill="#1b3b6f"/>
      <text x="109" y="31" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="14" font-weight="bold">1. Raw ProgFeed CSV</text>
      <text x="109" y="64" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="15.5" font-weight="bold">17,385 test rows</text>
      <text x="109" y="88" text-anchor="middle" fill="#334155" font-family="Segoe UI, Arial" font-size="13">215 consenting students</text>
      <text x="109" y="111" text-anchor="middle" fill="#0f766e" font-family="Segoe UI, Arial" font-size="12" font-weight="bold">SHA-256 · Gitignored</text>

      <line x1="214" y1="69" x2="250" y2="69" stroke="#1b3b6f" stroke-width="2.8" marker-end="url(#arrow)"/>

      <!-- Box 2 -->
      <rect x="256" y="10" width="210" height="118" rx="12" fill="#f1f5f9" stroke="#1b3b6f" stroke-width="2.2"/>
      <rect x="256" y="10" width="210" height="32" rx="10" fill="#1b3b6f"/>
      <text x="361" y="31" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="14" font-weight="bold">2. Submission Scoring</text>
      <text x="361" y="64" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="15.5" font-weight="bold">6,693 submissions</text>
      <text x="361" y="88" text-anchor="middle" fill="#334155" font-family="Segoe UI, Arial" font-size="13">Y_it = 100 · Σs / Σm</text>
      <text x="361" y="111" text-anchor="middle" fill="#475569" font-family="Segoe UI, Arial" font-size="12">4 randomized labs (05,06,07,09)</text>

      <line x1="468" y1="69" x2="504" y2="69" stroke="#1b3b6f" stroke-width="2.8" marker-end="url(#arrow)"/>

      <!-- Box 3 -->
      <rect x="510" y="10" width="214" height="118" rx="12" fill="#fff7ed" stroke="#c2410c" stroke-width="2.2"/>
      <rect x="510" y="10" width="214" height="32" rx="10" fill="#c2410c"/>
      <text x="617" y="31" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="14" font-weight="bold">3. Student–Lab Units</text>
      <text x="617" y="64" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="15.5" font-weight="bold">803 units → 280 failed</text>
      <text x="617" y="88" text-anchor="middle" fill="#334155" font-family="Segoe UI, Arial" font-size="13">90.5% in all 3 arms</text>
      <text x="617" y="111" text-anchor="middle" fill="#9a3412" font-family="Segoe UI, Arial" font-size="12" font-weight="bold">Assigned (A_i) ≠ Delivered (D_i)</text>

      <line x1="726" y1="69" x2="762" y2="69" stroke="#1b3b6f" stroke-width="2.8" marker-end="url(#arrow)"/>

      <!-- Box 4 -->
      <rect x="768" y="10" width="206" height="118" rx="12" fill="#ecfdf5" stroke="#047857" stroke-width="2.2"/>
      <rect x="768" y="10" width="206" height="32" rx="10" fill="#047857"/>
      <text x="871" y="31" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="14" font-weight="bold">4. Cluster Inference</text>
      <text x="871" y="64" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="15" font-weight="bold">5,000 Cluster Boot.</text>
      <text x="871" y="88" text-anchor="middle" fill="#334155" font-family="Segoe UI, Arial" font-size="13">Holm p + Hedges' g</text>
      <text x="871" y="111" text-anchor="middle" fill="#065f46" font-family="Segoe UI, Arial" font-size="12" font-weight="bold">ANCOVA OLS (157 clusters)</text>
    </svg>
    """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Final Pitch Deck — ProgFeed Reanalysis</title>
<style>
  @page {{
    size: 13.333in 7.5in;
    margin: 0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 0;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .slide {{
    width: 13.333in;
    height: 7.5in;
    padding: 0.38in 0.52in 0.36in 0.52in;
    position: relative;
    page-break-after: always;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    background: #ffffff;
  }}
  .slide:last-child {{ page-break-after: auto; }}
  .topbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2.5px solid #1b3b6f;
    padding-bottom: 8px;
    margin-bottom: 14px;
  }}
  .slide-title {{
    font-size: 21pt;
    font-weight: 800;
    color: #0f2547;
    letter-spacing: -0.3px;
    margin: 0;
  }}
  .pill {{
    background: #1b3b6f;
    color: #fff;
    font-size: 11.5pt;
    font-weight: 700;
    padding: 5px 14px;
    border-radius: 20px;
    white-space: nowrap;
  }}
  .pill.teal {{ background: #0f766e; }}
  .hero {{
    background: linear-gradient(135deg, #0f2547 0%, #1b437a 100%);
    color: #fff;
    border-radius: 14px;
    padding: 22px 28px;
    margin-bottom: 18px;
  }}
  .hero h1 {{
    font-size: 23.5pt;
    line-height: 1.2;
    margin: 0 0 10px 0;
    font-weight: 800;
  }}
  .hero-sub {{
    font-size: 12.2pt;
    color: #dbeafe;
    margin: 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }}
  .grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
  }}
  .card {{
    background: #f8fafc;
    border: 1.5px solid #cbd5e1;
    border-radius: 12px;
    padding: 16px 20px;
  }}
  .card.navy {{ border-top: 5px solid #1b3b6f; }}
  .card.green {{ border-top: 5px solid #047857; background: #f0fdf4; }}
  .card.orange {{ border-top: 5px solid #c2410c; background: #fff7ed; }}
  .card.blue {{ border-top: 5px solid #0284c7; background: #f0f9ff; }}
  .card h3 {{
    margin: 0 0 8px 0;
    font-size: 14pt;
    font-weight: 800;
    color: #0f2547;
  }}
  .card p, .card li {{
    font-size: 12pt;
    line-height: 1.4;
    color: #1e293b;
    margin: 0 0 7px 0;
  }}
  .card ul {{ margin: 0; padding-left: 18px; }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 10px;
  }}
  .kpi {{
    background: #f8fafc;
    border: 1.5px solid #cbd5e1;
    border-left: 6px solid #1b3b6f;
    border-radius: 10px;
    padding: 9px 13px;
  }}
  .kpi.win {{ border-left-color: #047857; background: #ecfdf5; }}
  .kpi.null {{ border-left-color: #c2410c; background: #fff7ed; }}
  .kpi-tag {{
    font-size: 8.8pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 2px;
  }}
  .kpi.null .kpi-tag {{ color: #9a3412; }}
  .kpi.win .kpi-tag {{ color: #065f46; }}
  .kpi-val {{
    font-size: 20pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.1;
  }}
  .kpi.win .kpi-val {{ color: #065f46; }}
  .kpi.null .kpi-val {{ color: #9a3412; }}
  .kpi-lbl {{
    font-size: 9.6pt;
    color: #475569;
    margin-top: 2px;
    font-weight: 600;
  }}
  .fig-card {{
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 12px;
    padding: 8px 14px 6px 14px;
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    flex: 1;
  }}
  .fig-card img {{
    max-width: 100%;
    max-height: 3.85in;
    object-fit: contain;
    margin: 0 auto;
    display: block;
  }}
  .tradeoff-row {{
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 12px;
    margin-top: 10px;
  }}
  .tradeoff-pill {{
    background: #0f2547;
    color: #ffffff;
    border-radius: 9px;
    padding: 8px 14px;
    font-size: 10.6pt;
    line-height: 1.3;
  }}
  .tradeoff-pill.alt {{
    background: #1e3a5f;
  }}
  .eq-pill {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 9px 13px;
    font-family: "Cambria Math", "Times New Roman", serif;
    font-size: 12.6pt;
    margin-bottom: 10px;
    color: #0f172a;
  }}
  .footer {{
    position: absolute;
    bottom: 0.15in;
    left: 0.52in;
    right: 0.52in;
    display: flex;
    justify-content: space-between;
    font-size: 9.2pt;
    color: #64748b;
    border-top: 1px solid #e2e8f0;
    padding-top: 5px;
  }}
  .mono {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 10.6pt;
    background: #e2e8f0;
    padding: 1px 5px;
    border-radius: 4px;
    color: #0f172a;
  }}
</style>
</head>
<body>

<!-- ==================== SLIDE 1 (0:00 - 1:00 | 60s) ==================== -->
<div class="slide">
  <div class="hero">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
      <span style="font-size:10.5pt;letter-spacing:1.2px;text-transform:uppercase;color:#93c5fd;font-weight:700;">Final Defense · Research Methods Capstone</span>
      <span class="pill teal">0:00 – 1:00 (60s) · Slide 1 / 4</span>
    </div>
    <h1>LLM-Generated Feedback &amp; Short-Term Programming Outcomes:<br/>A Cluster-Adjusted Reanalysis of ProgFeed</h1>
    <div class="hero-sub">
      <span><b>Adi Irgimbayev &amp; Alan Shmyrin</b> · School of Digital Technologies, Narxoz University</span>
      <span><b>ProgFeed</b> (UMass, CC BY 4.0 · 215 students · 17,385 rows)</span>
    </div>
  </div>

  <div class="grid-2" style="margin-bottom:18px;">
    <div class="card orange">
      <h3>Problem &amp; Analytical Gap</h3>
      <ul>
        <li><b>Score Ceiling:</b> Unlimited retries push <b>90–93%</b> of failing labs to 100%, masking feedback effects.</li>
        <li><b>Hidden Confounding:</b> Raw gains mix <b>starting-score headroom</b> with <b>within-student clustering</b>.</li>
      </ul>
    </div>
    <div class="card navy">
      <h3>Research Question &amp; Contrasts</h3>
      <ul>
        <li><b>Primary (<span class="mono">nl</span> vs. None):</b> Does natural-language feedback improve adjusted gain or reduce attempts?</li>
        <li><b>Secondary (<span class="mono">nl</span> vs. <span class="mono">tc</span>, <span class="mono">tc</span> vs. None):</b> Pairwise efficiency contrasts (Holm–Bonferroni adjusted).</li>
      </ul>
    </div>
  </div>

  <div class="grid-3" style="flex:1;">
    <div class="card blue">
      <h3>1. Reproducible Pipeline</h3>
      <p>SHA-256-verified ingestion &amp; 1-click run (<span class="mono">python run_all.py</span>) with tracked run logs.</p>
    </div>
    <div class="card navy">
      <h3>2. Headroom &amp; ANCOVA Audit</h3>
      <p>Separates assigned vs. delivered hints; Lab-FE + baseline ANCOVA removes raw headroom bias.</p>
    </div>
    <div class="card green">
      <h3>3. Secondary Efficiency Signal</h3>
      <p>Primary contrasts are null; exploratory <span class="mono">nl</span> vs. <span class="mono">tc</span> contrast cuts attempts (<b>Holm <i>p</i> = 0.022</b>).</p>
    </div>
  </div>

  <div class="footer">
    <span>Irgimbayev &amp; Shmyrin · Narxoz University · ProgFeed Reanalysis</span>
    <span>github.com/adiirgimbayevv/Methods_Adi_Alan · Slide 1 / 4</span>
  </div>
</div>

<!-- ==================== SLIDE 2 (1:00 - 2:30 | 90s) ==================== -->
<div class="slide">
  <div class="topbar">
    <h2 class="slide-title">Architecture, Randomization Audit &amp; Statistical Design</h2>
    <span class="pill">1:00 – 2:30 (90s) · Slide 2 / 4</span>
  </div>

  <div style="margin-bottom:16px;">{arch_svg}</div>

  <div class="grid-2" style="flex:1;">
    <div class="card navy">
      <h3>Core Equations (Eqs. 1–3)</h3>
      <div class="eq-pill"><b>(1)</b> &nbsp; <i>Y<sub>it</sub></i> = 100 &middot; (&Sigma;<sub><i>j</i></sub> <i>s<sub>ijt</sub></i>) / (&Sigma;<sub><i>j</i></sub> <i>m<sub>ijt</sub></i>)</div>
      <div class="eq-pill"><b>(2)</b> &nbsp; <i>G<sub>i</sub></i> = <i>Y<sub>iT<sub>i</sub></sub></i> &minus; <i>Y</i><sub><i>i</i>1</sub>, &nbsp;&nbsp; <i>g<sub>i</sub></i> = <i>G<sub>i</sub></i> / (100 &minus; <i>Y</i><sub><i>i</i>1</sub>)</div>
      <div class="eq-pill"><b>(3)</b> &nbsp; <i>G<sub>i</sub></i> = &beta;<sub>0</sub> + &beta;<sub>tc</sub><b>1</b>(<i>A<sub>i</sub></i>=1) + &beta;<sub>nl</sub><b>1</b>(<i>A<sub>i</sub></i>=2) + &beta;<sub>1</sub><i>Y</i><sub><i>i</i>1</sub> + &Sigma;&gamma;<sub>&ell;</sub><b>1</b>(<i>L<sub>i</sub></i>=&ell;) + &varepsilon;<sub><i>i</i></sub></div>
      <p style="margin-top:6px;margin-bottom:0;"><b>Efficiency:</b> Submissions to 100% (<i>K<sub>i</sub></i>) &amp; elapsed minutes (<i>n</i> = 256 solved).</p>
    </div>

    <div class="card green">
      <h3>Design &amp; Statistical Guardrails</h3>
      <ul>
        <li><b>4 Randomized Labs Only:</b> Labs 05, 06, 07, 09; initial failure balanced (<b>&chi;&sup2; <i>p</i> = 0.821</b>; baseline <i>p</i> = 0.447).</li>
        <li><b>90.5% Within-Student Crossover:</b> 191/211 students saw all 3 arms &rarr; <b>5,000 student-cluster bootstrap</b> + Holm.</li>
        <li><b>Cluster-Robust ANCOVA:</b> Lab FE + first-attempt score across <b>157 student clusters</b>.</li>
        <li><b>ITT + Per-Protocol:</b> Hint delivered in <b>70.3%</b> <span class="mono">tc</span> / <b>81.2%</b> <span class="mono">nl</span>; non-retry attrition <b>2.2–4.4%</b>.</li>
      </ul>
    </div>
  </div>

  <div class="footer">
    <span>Irgimbayev &amp; Shmyrin · Narxoz University · ProgFeed Reanalysis</span>
    <span>Methodology &amp; Guardrails · Slide 2 / 4</span>
  </div>
</div>

<!-- ==================== SLIDE 3 (2:30 - 4:00 | 90s) ==================== -->
<div class="slide">
  <div class="topbar">
    <h2 class="slide-title">Results: Null Primary Contrasts &amp; Secondary Efficiency Signal</h2>
    <span class="pill teal">2:30 – 4:00 (90s) · Slide 3 / 4</span>
  </div>

  <div class="kpi-row">
    <div class="kpi null">
      <div class="kpi-tag">Primary · Score Gain</div>
      <div class="kpi-val">&minus;0.75 pp</div>
      <div class="kpi-lbl">ANCOVA <span class="mono">nl</span> vs. None (<i>p</i> = 0.768, <i>R</i>&sup2; = 0.654)</div>
    </div>
    <div class="kpi null">
      <div class="kpi-tag">Primary · Attempts</div>
      <div class="kpi-val">&minus;0.49</div>
      <div class="kpi-lbl"><span class="mono">nl</span> vs. None · <b>Holm <i>p</i> = 0.092 (n.s.)</b></div>
    </div>
    <div class="kpi win">
      <div class="kpi-tag">Secondary · Attempts</div>
      <div class="kpi-val">&minus;0.72</div>
      <div class="kpi-lbl"><span class="mono">nl</span> vs. <span class="mono">tc</span> · <b>Holm <i>p</i> = 0.022</b> (<i>g</i> = &minus;0.39)</div>
    </div>
    <div class="kpi win">
      <div class="kpi-tag">Secondary · Median Time</div>
      <div class="kpi-val">5.7 min</div>
      <div class="kpi-lbl"><span class="mono">nl</span> vs. 10.4 (None) &amp; 13.8 (<span class="mono">tc</span>)</div>
    </div>
  </div>

  <div class="fig-card">
    <img src="data:image/png;base64,{fig_main}" alt="Main Contrasts and Attempts"/>
  </div>

  <div class="tradeoff-row">
    <div class="tradeoff-pill">
      <b>Ceiling Trade-Off (Fig. 3):</b> 90.1–92.7% reach 100% (Hake gain 0.91–0.94); by attempt 4, <b>91.0%</b> of <span class="mono" style="background:#1e3a8a;color:#fff;">nl</span> solved vs. <b>76.8%</b> <span class="mono" style="background:#1e3a8a;color:#fff;">tc</span>.
    </div>
    <div class="tradeoff-pill alt">
      <b>Supp. ETL Benchmark (17,385 rows):</b> <span class="mono" style="background:#0f766e;color:#fff;">pandas</span> pays ~2.9 ms setup overhead, then hits <b>{etl_speedup}</b> speedup.
    </div>
  </div>

  <div class="footer">
    <span>Irgimbayev &amp; Shmyrin · Narxoz University · ProgFeed Reanalysis</span>
    <span>Tables II–III &amp; Figs. 2–3 · Slide 3 / 4</span>
  </div>
</div>

<!-- ==================== SLIDE 4 (4:00 - 5:00 | 60s) ==================== -->
<div class="slide">
  <div class="topbar">
    <h2 class="slide-title">Limitations, Ethics, Conclusions &amp; Future Work</h2>
    <span class="pill teal">4:00 – 5:00 (60s) · Slide 4 / 4</span>
  </div>

  <div class="grid-4" style="margin-bottom:18px;">
    <div class="card orange">
      <h3>Internal Validity</h3>
      <p>Post-failure subset; <b>70–81%</b> delivery; <b>2.2–4.4%</b> non-retry attrition.</p>
    </div>
    <div class="card orange">
      <h3>Construct Validity</h3>
      <p>90–93% ceiling; <b>no critical-thinking scale or delayed post-test</b>.</p>
    </div>
    <div class="card navy">
      <h3>Statistical Validity</h3>
      <p>Modest failing <i>n</i> = 91–96; mitigated via cluster bootstrap &amp; Holm.</p>
    </div>
    <div class="card green">
      <h3>External &amp; Ethics</h3>
      <p>Single CS1 course. De-identified <b>CC BY 4.0</b>; raw CSV gitignored + <b>SHA-256</b>.</p>
    </div>
  </div>

  <div class="grid-2" style="flex:1;">
    <div class="card blue">
      <h3>Take-Home Conclusions</h3>
      <ul>
        <li><b>Primary Null:</b> No adjusted score-gain benefit (<i>p</i> = 0.768) and no Holm-significant attempt drop vs. no feedback (<i>p</i> = 0.092).</li>
        <li><b>Secondary Signal:</b> <span class="mono">nl</span> beats <span class="mono">tc</span> by <b>&minus;0.72 attempts</b> (Holm <i>p</i> = 0.022) and cuts median time (5.7 vs. 13.8 min).</li>
        <li><b>Scope Guardrail:</b> Faster assisted debugging &ne; proven unaided mastery.</li>
      </ul>
    </div>
    <div class="card green">
      <h3>Future Work (Next Studies)</h3>
      <ul>
        <li>Pair assisted lab logs with <b>unaided post-tests</b> &amp; delayed retention tasks.</li>
        <li>Add automated <b>LLM hint-accuracy audits</b> at every error event.</li>
      </ul>
      <div style="margin-top:12px;padding-top:10px;border-top:1.5px solid #bbf7d0;">
        <div style="font-size:11.5pt;font-weight:800;color:#065f46;margin-bottom:5px;">Delivered &amp; Reproducible (Completed)</div>
        <p style="margin:0 0 4px 0;font-size:11.2pt;"><b>1-Click Run:</b> <span class="mono">python run_all.py</span> &rarr; <span class="mono">results/pipeline_run.log</span></p>
        <p style="margin:0;font-size:11.2pt;"><b>Camera-Ready PDF:</b> 4-page <span class="mono">IEEEtran</span> LaTeX (<span class="mono">docs/task4_ieee.tex</span>)</p>
      </div>
    </div>
  </div>

  <div class="footer">
    <span>Irgimbayev &amp; Shmyrin · Thank You! Questions &amp; Live Q&amp;A (3 min)</span>
    <span>github.com/adiirgimbayevv/Methods_Adi_Alan · Slide 4 / 4</span>
  </div>
</div>

</body>
</html>
"""


def build() -> Path:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    html = build_html()
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "pitch_deck.html"
        tmp_pdf = Path(tmpdir) / "pitch_deck.pdf"
        html_path.write_text(html, encoding="utf-8")
        browser = find_browser()
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={tmp_pdf}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not tmp_pdf.exists():
            raise RuntimeError(f"Browser PDF slide build failed ({res.returncode}): {res.stderr}")
        staged_pdf = OUT_PDF.with_suffix(".tmp.pdf")
        shutil.copyfile(tmp_pdf, staged_pdf)
        staged_pdf.replace(OUT_PDF)
    print(f"Built 4-slide Pitch Deck PDF -> {OUT_PDF.relative_to(ROOT)} ({OUT_PDF.stat().st_size:,} bytes)")
    return OUT_PDF


if __name__ == "__main__":
    build()
