"""Verify that every quantitative claim in README.md matches docs/metrics.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS_PATH = ROOT / "docs" / "metrics.json"
README_PATH = ROOT / "README.md"


def main() -> int:
    if not METRICS_PATH.exists():
        print("FAIL: docs/metrics.json not found.")
        return 1
    if not README_PATH.exists():
        print("FAIL: README.md not found.")
        return 1

    m = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    readme = README_PATH.read_text(encoding="utf-8")

    required_tokens = [
        f"{m['tests_passed']} tests",
        f"{m['line_coverage_pct']:.2f}%",
        f"${m['raw_ebitda_usd']:,.2f}",
        f"${m['canonical_ebitda_usd']:,.2f}",
        f"${m['total_ebitda_distortion_usd']:,.2f}",
        f"${m['gross_abs_distortion_usd']:,.2f}",
        f"${m['shared_double_count_usd']:,.2f}",
        f"${m['orphan_dropped_opex_usd']:,.2f}",
        f"${m['contra_sign_flip_ebitda_impact_usd']:,.2f}",
        f"${m['ic_imbalance_plug_usd']:,.2f}",
        f"${m['canonical_constant_py_ebitda_usd']:,.2f}",
        f"${m['fx_translation_ebitda_impact_usd']:,.2f}",
        f"${m['sql_conservation_drift_usd']:.2f}",
        f"{m['resolution_floor_pct']:.2f}%",
        f"${m['shock_neg10_ebitda_usd']:,.2f}",
        f"${m['shock_pos10_ebitda_usd']:,.2f}",
    ]

    missing = [tok for tok in required_tokens if tok not in readme]
    if missing:
        print("FAIL: README.md is missing or out-of-sync with docs/metrics.json tokens:")
        for tok in missing:
            print(f"  - {tok}")
        return 1

    print(f"PASS: all {len(required_tokens)} anchored metrics verified in README.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
