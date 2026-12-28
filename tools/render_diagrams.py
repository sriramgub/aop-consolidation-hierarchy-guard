"""Render Sage Silk banner, architecture diagram, 3 charts, and social preview."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
CHARTS_DIR = DOCS_DIR / "charts"
ASSETS_DIR = ROOT / "assets"
RESULTS_DIR = ROOT / "experiments" / "results"


def _load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def render_banner_svg() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 280" width="1200" height="280">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F7F9F4"/>
      <stop offset="52%" stop-color="#E8EFE2"/>
      <stop offset="100%" stop-color="#D4E1CB"/>
    </linearGradient>
    <linearGradient id="accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#4F6F52"/>
      <stop offset="100%" stop-color="#8FA876"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="280" rx="20" fill="url(#bg)"/>
  <circle cx="1070" cy="60" r="145" fill="#8FA876" fill-opacity="0.16"/>
  <circle cx="130" cy="245" r="115" fill="#D9DFC8" fill-opacity="0.45"/>
  <rect x="64" y="46" width="88" height="5" rx="2.5" fill="url(#accent)"/>
  <text x="64" y="106" font-family="Georgia, 'Times New Roman', serif" font-size="44"
        font-weight="700" fill="#213124">AOP Consolidation Hierarchy Guard</text>
  <text x="64" y="148" font-family="'Segoe UI', Arial, sans-serif" font-size="19"
        fill="#4A5D4C">Multi-Entity Rollup Validation, Intercompany Elimination, FX Translation Bridge &amp; SQL Parity</text>
  <rect x="64" y="182" width="246" height="44" rx="10" fill="#FFFFFF" fill-opacity="0.84"
        stroke="#C5D5BC" stroke-width="1.2"/>
  <text x="82" y="200" font-family="'Segoe UI', Arial, sans-serif" font-size="11"
        font-weight="700" fill="#466849">GROSS MASKED DISTORTION</text>
  <text x="82" y="218" font-family="'Segoe UI', Arial, sans-serif" font-size="16"
        font-weight="700" fill="#213124">$2,064,900.00 (5 faults)</text>
  <rect x="330" y="182" width="246" height="44" rx="10" fill="#FFFFFF" fill-opacity="0.84"
        stroke="#C5D5BC" stroke-width="1.2"/>
  <text x="348" y="200" font-family="'Segoe UI', Arial, sans-serif" font-size="11"
        font-weight="700" fill="#466849">CANONICAL EBITDA</text>
  <text x="348" y="218" font-family="'Segoe UI', Arial, sans-serif" font-size="16"
        font-weight="700" fill="#213124">$11,112,100.00</text>
  <rect x="596" y="182" width="238" height="44" rx="10" fill="#FFFFFF" fill-opacity="0.84"
        stroke="#C5D5BC" stroke-width="1.2"/>
  <text x="614" y="200" font-family="'Segoe UI', Arial, sans-serif" font-size="11"
        font-weight="700" fill="#466849">PURE FX IMPACT (PY FX)</text>
  <text x="614" y="218" font-family="'Segoe UI', Arial, sans-serif" font-size="16"
        font-weight="700" fill="#213124">+$68,250.00</text>
  <rect x="854" y="182" width="224" height="44" rx="10" fill="#FFFFFF" fill-opacity="0.84"
        stroke="#C5D5BC" stroke-width="1.2"/>
  <text x="872" y="200" font-family="'Segoe UI', Arial, sans-serif" font-size="11"
        font-weight="700" fill="#466849">SQL PARITY DRIFT</text>
  <text x="872" y="218" font-family="'Segoe UI', Arial, sans-serif" font-size="16"
        font-weight="700" fill="#213124">$0.00 (4 entities)</text>
</svg>
"""
    (DOCS_DIR / "banner.svg").write_text(svg, encoding="utf-8")


def render_architecture_svg() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 340" width="1120" height="340">
  <rect width="1120" height="340" rx="16" fill="#F9FBF7" stroke="#D3DFCC" stroke-width="1.5"/>
  <text x="40" y="42" font-family="Georgia, serif" font-size="22" font-weight="700" fill="#213124">
    Multi-Entity AOP Consolidation, Hierarchy Guard &amp; FX Bridge Architecture
  </text>

  <rect x="40" y="76" width="214" height="190" rx="12" fill="#FFFFFF" stroke="#BDD0B4" stroke-width="1.5"/>
  <text x="58" y="106" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#466849">1. ENTITY SUBMISSIONS</text>
  <text x="58" y="134" font-family="Arial, sans-serif" font-size="12" fill="#2B3D2E">4 Regional Subsidiaries</text>
  <text x="58" y="154" font-family="Arial, sans-serif" font-size="11" fill="#526655">US-CORP (USD), UK-EMEA (GBP)</text>
  <text x="58" y="172" font-family="Arial, sans-serif" font-size="11" fill="#526655">IN-APAC (INR), SG-APAC (SGD)</text>
  <text x="58" y="202" font-family="Arial, sans-serif" font-size="12" fill="#2B3D2E">data/hierarchy.json</text>
  <text x="58" y="222" font-family="Arial, sans-serif" font-size="11" fill="#526655">12 accounts, 38 GL lines</text>
  <text x="58" y="240" font-family="Arial, sans-serif" font-size="11" fill="#526655">Budget vs. Constant-PY FX</text>

  <line x1="254" y1="170" x2="296" y2="170" stroke="#5D7D5F" stroke-width="2"/>
  <polygon points="296,164 308,170 296,176" fill="#5D7D5F"/>

  <rect x="308" y="76" width="246" height="190" rx="12" fill="#F1F6ED" stroke="#5D7D5F" stroke-width="1.8"/>
  <text x="326" y="106" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#3D5E40">2. HIERARCHY &amp; IC GUARD</text>
  <text x="326" y="134" font-family="Arial, sans-serif" font-size="12" fill="#213124">run_consolidation_audit()</text>
  <text x="326" y="156" font-family="Arial, sans-serif" font-size="11" fill="#3E5141">- Shared-parent double-count</text>
  <text x="326" y="176" font-family="Arial, sans-serif" font-size="11" fill="#3E5141">- Orphan unmapped accounts</text>
  <text x="326" y="196" font-family="Arial, sans-serif" font-size="11" fill="#3E5141">- Contra-revenue sign-flips</text>
  <text x="326" y="216" font-family="Arial, sans-serif" font-size="11" fill="#3E5141">- IC elimination &amp; plug check</text>
  <text x="326" y="236" font-family="Arial, sans-serif" font-size="11" fill="#3E5141">- Budget vs. Constant-PY FX</text>

  <line x1="554" y1="170" x2="596" y2="170" stroke="#5D7D5F" stroke-width="2"/>
  <polygon points="596,164 608,170 596,176" fill="#5D7D5F"/>

  <rect x="608" y="76" width="218" height="190" rx="12" fill="#FFFFFF" stroke="#BDD0B4" stroke-width="1.5"/>
  <text x="626" y="106" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#466849">3. SQLITE CONSOL LEDGER</text>
  <text x="626" y="134" font-family="Arial, sans-serif" font-size="12" fill="#2B3D2E">aop_consolidation_schema.sql</text>
  <text x="626" y="156" font-family="Arial, sans-serif" font-size="11" fill="#526655">vw_consolidated_pnl</text>
  <text x="626" y="176" font-family="Arial, sans-serif" font-size="11" fill="#526655">vw_entity_fx_bridge</text>
  <text x="626" y="196" font-family="Arial, sans-serif" font-size="11" fill="#526655">vw_ic_elimination_audit</text>
  <text x="626" y="226" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#2D6A4F">Conservation Drift: $0.00</text>

  <line x1="826" y1="170" x2="868" y2="170" stroke="#5D7D5F" stroke-width="2"/>
  <polygon points="868,164 880,170 868,176" fill="#5D7D5F"/>

  <rect x="880" y="76" width="200" height="190" rx="12" fill="#FFFFFF" stroke="#5D7D5F" stroke-width="1.6"/>
  <text x="896" y="106" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#466849">4. CI &amp; POLICY GATES</text>
  <text x="896" y="134" font-family="Arial, sans-serif" font-size="11" fill="#2B3D2E">audit (raw) -&gt; exit 2</text>
  <text x="896" y="154" font-family="Arial, sans-serif" font-size="11" fill="#2B3D2E">audit --mode remediated -&gt; 0</text>
  <text x="896" y="174" font-family="Arial, sans-serif" font-size="11" fill="#2B3D2E">fx-bridge -&gt; entity table</text>
  <text x="896" y="194" font-family="Arial, sans-serif" font-size="11" fill="#2B3D2E">hierarchy -&gt; 5 fault trace</text>
  <text x="896" y="226" font-family="Arial, sans-serif" font-size="11" font-weight="700" fill="#4E6E50">Resolution Floor: 2.63%</text>

  <text x="40" y="308" font-family="Arial, sans-serif" font-size="12" fill="#526655">
    Zero external runtime dependencies | 97 unit &amp; property tests | 99.43% line coverage
  </text>
</svg>
"""
    (DOCS_DIR / "architecture.svg").write_text(svg, encoding="utf-8")


def render_charts() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    exp1 = _load_json(RESULTS_DIR / "exp01_raw_vs_canonical_bridge.json")
    exp2 = _load_json(RESULTS_DIR / "exp02_fx_translation_sensitivity.json")
    s1 = exp1["summary"]
    assert isinstance(s1, dict)

    # Chart 1: EBITDA Distortion Bridge (Raw -> Faults -> Canonical)
    categories = [
        "Shared-Parent\nDouble-Count",
        "Contra-Revenue\nSign-Flip",
        "Orphan Account\nDropped OpEx",
        "IC Elimination\nPlug",
        "Net EBITDA\nDistortion",
    ]
    values = [
        -s1["shared_double_count_usd"] / 1_000.0,
        s1["contra_sign_flip_ebitda_impact_usd"] / 1_000.0,
        s1["orphan_dropped_opex_usd"] / 1_000.0,
        s1["ic_imbalance_plug_usd"] / 1_000.0,
        s1["total_ebitda_distortion_usd"] / 1_000.0,
    ]
    colors = ["#4F6F52", "#B56555", "#C78D52", "#8FA876", "#2B4130"]

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=160)
    fig.patch.set_facecolor("#F9FBF7")
    ax.set_facecolor("#FFFFFF")
    bars = ax.bar(categories, values, color=colors, width=0.56)
    ax.axhline(0, color="#3A4B3C", linewidth=1.1)
    ax.set_title(
        "Offsetting Consolidation Faults: $2,064.9K Gross Distortion Masks +$247.3K Net Error",
        fontsize=12.0,
        fontweight="bold",
        color="#213124",
        pad=14,
    )
    ax.set_ylabel("EBITDA Impact ($ Thousands)", fontsize=10.5, color="#3A4B3C")
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#9EB09E")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, val in zip(bars, values):
        va = "bottom" if val >= 0 else "top"
        offset = 5 if val >= 0 else -12
        ax.annotate(
            f"${val:+,.1f}K",
            xy=(bar.get_x() + bar.get_width() / 2, val),
            xytext=(0, offset),
            textcoords="offset points",
            ha="center",
            va=va,
            fontsize=8.8,
            fontweight="bold",
            color="#213124",
        )
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "ebitda_distortion_waterfall.png", dpi=160)
    plt.close(fig)

    # Chart 2: Entity Budget vs. Constant-PY EBITDA Bridge
    ents = exp2["baseline_entities"]
    assert isinstance(ents, list)
    e_labels = [f"{e['entity_code']}\n({e['currency']})" for e in ents]
    bud_vals = [e["budget_ebitda_usd"] / 1_000_000.0 for e in ents]
    cpy_vals = [e["constant_py_ebitda_usd"] / 1_000_000.0 for e in ents]
    x = np.arange(len(e_labels))
    w = 0.34

    fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=160)
    fig.patch.set_facecolor("#F9FBF7")
    ax.set_facecolor("#FFFFFF")
    b1 = ax.bar(x - w / 2, bud_vals, w, label="FY2026 Budget FX EBITDA ($M)", color="#5B7B5C")
    b2 = ax.bar(x + w / 2, cpy_vals, w, label="Constant Prior-Year FX EBITDA ($M)", color="#BACCA9")
    ax.set_title(
        "Entity-Level Consolidated EBITDA: Budget FX vs. Constant Prior-Year FX",
        fontsize=12.2,
        fontweight="bold",
        color="#213124",
        pad=14,
    )
    ax.set_ylabel("EBITDA ($ Millions)", fontsize=10.5, color="#3A4B3C")
    ax.set_xticks(x)
    ax.set_xticklabels(e_labels, fontsize=9.8, color="#213124")
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#9EB09E")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#D3DFCC", fontsize=9.2)

    for bars_set in (b1, b2):
        for bar in bars_set:
            h = bar.get_height()
            ax.annotate(
                f"${h:,.2f}M",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8.2,
                color="#213124",
            )
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "entity_fx_bridge.png", dpi=160)
    plt.close(fig)

    # Chart 3: Non-USD FX Shock Sensitivity Curve (-10% to +10%)
    rows2 = exp2["rows"]
    assert isinstance(rows2, list)
    shocks = [r["fx_shock_pct"] for r in rows2]
    ebitdas = [r["canonical_ebitda_usd"] / 1_000_000.0 for r in rows2]
    fx_imps = [r["fx_translation_impact_usd"] / 1_000.0 for r in rows2]

    fig, ax1 = plt.subplots(figsize=(9.5, 4.9), dpi=160)
    fig.patch.set_facecolor("#F9FBF7")
    ax1.set_facecolor("#FFFFFF")
    l1 = ax1.plot(shocks, ebitdas, marker="o", linewidth=2.6, color="#2E4C34", label="Consolidated EBITDA ($M)")
    ax1.set_xlabel("Non-USD Currency Shock vs. Budget FX (%)", fontsize=10.5, color="#3A4B3C")
    ax1.set_ylabel("Consolidated EBITDA ($ Millions)", fontsize=10.5, color="#2E4C34")
    ax1.set_xticks(shocks)
    ax1.set_xticklabels([f"{s:+.0f}%" for s in shocks])
    ax1.grid(axis="both", linestyle="--", alpha=0.35, color="#9EB09E")

    ax2 = ax1.twinx()
    l2 = ax2.plot(shocks, fx_imps, marker="s", linewidth=2.4, linestyle="--", color="#8A9E6D", label="FX Translation Impact ($K)")
    ax2.set_ylabel("FX Impact vs. Constant-PY ($K)", fontsize=10.5, color="#5E7346")

    for sh, imp in zip(shocks, fx_imps):
        ax2.annotate(
            f"${imp:+,.0f}K",
            xy=(sh, imp),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8.4,
            fontweight="bold",
            color="#3D563B",
        )
    lines = l1 + l2
    ax1.legend(lines, [ln.get_label() for ln in lines], loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#D3DFCC")
    ax1.set_title(
        "Consolidated EBITDA FX Sensitivity: GBP, INR, and SGD Shock Curve (-10% to +10%)",
        fontsize=12.0,
        fontweight="bold",
        color="#213124",
        pad=14,
    )
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "fx_shock_sensitivity.png", dpi=160)
    plt.close(fig)


def render_social_preview() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    metrics = _load_json(DOCS_DIR / "metrics.json")
    bg = Image.open(DOCS_DIR / "bg-sage-silk.jpg").convert("RGBA").resize((1280, 640))

    overlay = Image.new("RGBA", (1280, 640), (247, 250, 245, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        [(56, 56), (1224, 584)],
        radius=28,
        fill=(250, 253, 248, 224),
        outline=(111, 143, 114, 185),
        width=3,
    )

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 48)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 23)
        font_kpi_lbl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
        font_kpi_val = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 29)
    except OSError:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        font_kpi_lbl = ImageFont.load_default()
        font_kpi_val = ImageFont.load_default()

    draw.rectangle([(104, 112), (210, 120)], fill=(79, 111, 82, 255))
    draw.text((104, 138), "AOP Consolidation Hierarchy Guard", fill=(33, 49, 36, 255), font=font_title)
    draw.text(
        (104, 210),
        "Multi-Entity Rollup Validation, IC Elimination, FX Bridge & SQL Parity",
        fill=(74, 93, 76, 255),
        font=font_sub,
    )

    cards = [
        ("GROSS DISTORTION", "$2,064,900.00"),
        ("CANONICAL EBITDA", "$11,112,100.00"),
        ("FX BRIDGE IMPACT", "+$68,250.00"),
        ("SQL PARITY DRIFT", "$0.00"),
    ]
    start_x = 104
    card_w = 250
    gap = 24
    for idx, (lbl, val) in enumerate(cards):
        x0 = start_x + idx * (card_w + gap)
        draw.rounded_rectangle(
            [(x0, 310), (x0 + card_w, 444)],
            radius=16,
            fill=(255, 255, 255, 240),
            outline=(197, 213, 188, 220),
            width=2,
        )
        draw.text((x0 + 18, 336), lbl, fill=(70, 104, 73, 255), font=font_kpi_lbl)
        draw.text((x0 + 18, 376), val, fill=(33, 49, 36, 255), font=font_kpi_val)

    draw.text(
        (104, 514),
        f"Sriram Gubbala  |  Python 3.11+ & SQLite  |  {metrics['tests_passed']} Tests  |  {metrics['line_coverage_pct']:.2f}% Coverage",
        fill=(74, 93, 76, 255),
        font=font_sub,
    )

    out = Image.alpha_composite(bg, overlay).convert("RGB")
    out.save(ASSETS_DIR / "social-preview.png", format="PNG", optimize=True)


def main() -> int:
    render_banner_svg()
    render_architecture_svg()
    render_charts()
    render_social_preview()
    print("Rendered banner.svg, architecture.svg, 3 charts, and social-preview.png.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
