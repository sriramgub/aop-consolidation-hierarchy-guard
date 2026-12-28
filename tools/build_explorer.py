"""Build dual-published Sage Silk GitHub Pages explorer at / and docs/."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "experiments" / "results"


def _load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _build_css(bg_url: str) -> str:
    return f""":root {{
  --bg-page: #F4F7F0;
  --surface: rgba(252, 254, 250, 0.80);
  --surface-strong: rgba(255, 255, 253, 0.92);
  --border: rgba(120, 150, 118, 0.30);
  --text-main: #213124;
  --text-muted: #506352;
  --accent: #4F6F52;
  --accent-soft: rgba(111, 143, 114, 0.16);
  --shadow: 0 18px 42px rgba(34, 52, 36, 0.10);
}}

[data-theme="dark"] {{
  --bg-page: #131B15;
  --surface: rgba(26, 37, 29, 0.84);
  --surface-strong: rgba(34, 48, 37, 0.94);
  --border: rgba(164, 194, 152, 0.24);
  --text-main: #EDF4EA;
  --text-muted: #BDD0BA;
  --accent: #A5C691;
  --accent-soft: rgba(165, 198, 145, 0.18);
  --shadow: 0 18px 44px rgba(0, 0, 0, 0.45);
}}

* {{ box-sizing: border-box; }}

body {{
  margin: 0;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--text-main);
  background-color: var(--bg-page);
  background-image: linear-gradient(
      135deg,
      rgba(247, 250, 244, 0.60),
      rgba(229, 238, 222, 0.56)
    ),
    url('{bg_url}');
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  min-height: 100vh;
  line-height: 1.6;
}}

[data-theme="dark"] body {{
  background-image: linear-gradient(
      135deg,
      rgba(16, 24, 18, 0.86),
      rgba(26, 37, 28, 0.84)
    ),
    url('{bg_url}');
}}

.wrap {{ max-width: 1120px; margin: 0 auto; padding: 36px 24px 64px; }}

.glass {{
  background: var(--surface);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: 20px;
  box-shadow: var(--shadow);
}}

.hero {{
  padding: 32px 34px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 24px;
}}

.eyebrow {{
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 8px;
}}

h1, h2 {{
  font-family: 'Cormorant Garamond', Georgia, serif;
  margin: 0 0 10px;
  line-height: 1.15;
}}
h1 {{ font-size: 42px; font-weight: 700; }}
h2 {{ font-size: 28px; font-weight: 700; }}

.subtitle {{ color: var(--text-muted); margin: 0; max-width: 730px; font-size: 15px; }}

.theme-btn {{
  background: var(--surface-strong);
  color: var(--text-main);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 10px 18px;
  font-weight: 600;
  font-size: 13px;
  cursor: pointer;
  white-space: nowrap;
}}

.kpi-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}}
.kpi-card {{ padding: 20px 22px; }}
.kpi-label {{
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
  margin-bottom: 6px;
}}
.kpi-value {{ font-size: 28px; font-weight: 700; margin-bottom: 4px; }}
.kpi-note {{ font-size: 13px; color: var(--text-muted); }}

.panel {{ padding: 26px 28px; margin-bottom: 24px; }}
.controls {{ display: flex; align-items: center; gap: 16px; flex-wrap: wrap; margin-bottom: 18px; }}
input[type="range"] {{ accent-color: var(--accent); width: 240px; }}
.pill {{
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 700;
  font-size: 13px;
}}

table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ text-align: left; padding: 12px 10px; border-bottom: 1px solid var(--border); }}
th {{ font-size: 12px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; }}

.chart-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}}
.chart-card {{ padding: 18px; }}
.chart-card img {{ width: 100%; border-radius: 12px; display: block; }}

footer {{ text-align: center; color: var(--text-muted); font-size: 13px; margin-top: 18px; }}
"""


def _build_html(
    css_href: str,
    chart_prefix: str,
    exp1: dict[str, object],
    exp2: dict[str, object],
) -> str:
    s1 = exp1["summary"]
    assert isinstance(s1, dict)
    faults = s1["faults"]
    assert isinstance(faults, list)
    ents = exp2["baseline_entities"]
    assert isinstance(ents, list)
    fx_rows = exp2["rows"]
    assert isinstance(fx_rows, list)

    gross_str = f"${exp1['gross_abs_distortion_usd']:,.2f}"
    canon_str = f"${s1['canonical_ebitda_usd']:,.2f}"
    raw_str = f"${s1['raw_ebitda_usd']:,.2f}"
    net_dist_str = f"+${s1['total_ebitda_distortion_usd']:,.2f}"
    fx_imp_str = f"+${s1['fx_translation_ebitda_impact_usd']:,.2f}"
    cpy_str = f"${s1['canonical_constant_py_ebitda_usd']:,.2f}"

    fault_lines = []
    for f in faults:
        fault_lines.append(
            f"<tr><td><strong>{f['fault_type']}</strong></td>"
            f"<td>{f['entity_code']}</td>"
            f"<td><code>{f['account_code']}</code></td>"
            f"<td class='num'>${f['ebitda_impact_usd']:+,.2f}</td>"
            f"<td>{f['detail']}</td></tr>"
        )
    fault_tbody = "\n          ".join(fault_lines)

    ent_lines = []
    for e in ents:
        ent_lines.append(
            f"<tr><td><strong>{e['entity_code']}</strong></td>"
            f"<td>{e['region']}</td>"
            f"<td>{e['currency']}</td>"
            f"<td class='num'>${e['budget_ebitda_usd']:,.2f}</td>"
            f"<td class='num'>${e['constant_py_ebitda_usd']:,.2f}</td>"
            f"<td class='num'>${e['fx_ebitda_impact_usd']:+,.2f}</td></tr>"
        )
    ent_tbody = "\n          ".join(ent_lines)
    fx_json = json.dumps(fx_rows)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AOP Consolidation Hierarchy Guard | Interactive Explorer</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{css_href}" />
</head>
<body>
  <main class="wrap">
    <header class="glass hero">
      <div>
        <div class="eyebrow">Enterprise FP&amp;A Consolidation Controls</div>
        <h1>AOP Consolidation Hierarchy Guard</h1>
        <p class="subtitle">
          Deterministic multi-entity Annual Operating Plan validator catching Essbase-style
          shared-parent double-counts, orphan accounts, contra-revenue sign-flips, asymmetric
          intercompany plugs, and non-USD FX translation variance across 4 regional subsidiaries.
        </p>
      </div>
      <button class="theme-btn" id="themeToggle" type="button">Deep Moss Dark</button>
    </header>

    <section class="kpi-grid">
      <div class="glass kpi-card">
        <div class="kpi-label">Gross Masked Distortion</div>
        <div class="kpi-value">{gross_str}</div>
        <div class="kpi-note">5 offsetting faults net to {net_dist_str}</div>
      </div>
      <div class="glass kpi-card">
        <div class="kpi-label">Canonical EBITDA</div>
        <div class="kpi-value">{canon_str}</div>
        <div class="kpi-note">Raw submission overstated at {raw_str}</div>
      </div>
      <div class="glass kpi-card">
        <div class="kpi-label">Pure FX Translation Impact</div>
        <div class="kpi-value">{fx_imp_str}</div>
        <div class="kpi-note">Constant Prior-Year FX EBITDA: {cpy_str}</div>
      </div>
      <div class="glass kpi-card">
        <div class="kpi-label">SQLite Ledger Parity</div>
        <div class="kpi-value">$0.00</div>
        <div class="kpi-note">38 translated lines verified across 3 SQL views</div>
      </div>
    </section>

    <section class="glass panel">
      <h2>Interactive Non-USD FX Shock Simulator (GBP, INR, SGD)</h2>
      <div class="controls">
        <label for="fxRange"><strong>Non-USD FX Shock vs. Budget Rate:</strong></label>
        <input id="fxRange" type="range" min="0" max="4" step="1" value="2" />
        <span class="pill" id="fxLabel">0.0% (Baseline)</span>
      </div>
      <div class="kpi-grid" style="margin-bottom: 0;">
        <div class="glass kpi-card">
          <div class="kpi-label">Consolidated EBITDA</div>
          <div class="kpi-value" id="simEbitda">{canon_str}</div>
        </div>
        <div class="glass kpi-card">
          <div class="kpi-label">Constant-PY FX EBITDA</div>
          <div class="kpi-value" id="simCpy">{cpy_str}</div>
        </div>
        <div class="glass kpi-card">
          <div class="kpi-label">Net FX Translation Impact</div>
          <div class="kpi-value" id="simFx">{fx_imp_str}</div>
        </div>
      </div>
    </section>

    <section class="glass panel">
      <h2>Detected Hierarchy, Sign &amp; Intercompany Faults (Raw Mode)</h2>
      <table>
        <thead>
          <tr>
            <th>Fault Type</th>
            <th>Entity</th>
            <th>Account</th>
            <th class="num">EBITDA Impact</th>
            <th>Diagnostic Detail</th>
          </tr>
        </thead>
        <tbody>
          {fault_tbody}
        </tbody>
      </table>
    </section>

    <section class="glass panel">
      <h2>Entity-Level FX Translation Bridge (Baseline)</h2>
      <table>
        <thead>
          <tr>
            <th>Entity</th>
            <th>Region</th>
            <th>Currency</th>
            <th class="num">Budget FX EBITDA</th>
            <th class="num">Constant-PY FX EBITDA</th>
            <th class="num">Pure FX Impact</th>
          </tr>
        </thead>
        <tbody>
          {ent_tbody}
        </tbody>
      </table>
    </section>

    <section class="chart-grid">
      <div class="glass chart-card">
        <img src="{chart_prefix}ebitda_distortion_waterfall.png" alt="EBITDA distortion bridge chart" />
      </div>
      <div class="glass chart-card">
        <img src="{chart_prefix}entity_fx_bridge.png" alt="Entity FX translation bridge chart" />
      </div>
      <div class="glass chart-card">
        <img src="{chart_prefix}fx_shock_sensitivity.png" alt="FX shock sensitivity curve chart" />
      </div>
    </section>

    <footer>
      Built by Sriram Gubbala | Deterministic Python 3.11+ &amp; SQLite Multi-Entity AOP Consolidation Guard
    </footer>
  </main>

  <script>
    const fxData = {fx_json};
    const fmt = (n) => "$" + Number(n).toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
    const fmtSigned = (n) => (Number(n) >= 0 ? "+" : "-") + fmt(Math.abs(n));
    const slider = document.getElementById("fxRange");
    const updateFx = () => {{
      const row = fxData[Number(slider.value)];
      const sh = Number(row.fx_shock_pct);
      document.getElementById("fxLabel").textContent = (sh > 0 ? "+" : "") + sh.toFixed(1) + "%";
      document.getElementById("simEbitda").textContent = fmt(row.canonical_ebitda_usd);
      document.getElementById("simCpy").textContent = fmt(row.constant_py_ebitda_usd);
      document.getElementById("simFx").textContent = fmtSigned(row.fx_translation_impact_usd);
    }};
    slider.addEventListener("input", updateFx);

    const btn = document.getElementById("themeToggle");
    btn.addEventListener("click", () => {{
      const html = document.documentElement;
      const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
      html.setAttribute("data-theme", next);
      btn.textContent = next === "dark" ? "Sage Silk Light" : "Deep Moss Dark";
    }});
  </script>
</body>
</html>
"""


def main() -> int:
    exp1 = _load_json(RESULTS_DIR / "exp01_raw_vs_canonical_bridge.json")
    exp2 = _load_json(RESULTS_DIR / "exp02_fx_translation_sensitivity.json")

    (ROOT / "styles.css").write_text(_build_css("docs/bg-sage-silk.jpg"), encoding="utf-8")
    (ROOT / "index.html").write_text(
        _build_html("styles.css", "docs/charts/", exp1, exp2),
        encoding="utf-8",
    )

    (ROOT / "docs" / "styles.css").write_text(_build_css("bg-sage-silk.jpg"), encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(
        _build_html("styles.css", "charts/", exp1, exp2),
        encoding="utf-8",
    )
    print("Built dual-published Sage Silk explorer at / and docs/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
