"""Run all four deterministic AOP consolidation experiments."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments import (  # noqa: E402
    exp01_raw_vs_canonical_bridge,
    exp02_fx_translation_sensitivity,
    exp03_ic_elimination_audit,
    exp04_sql_conservation_parity,
)


def main() -> int:
    r1 = exp01_raw_vs_canonical_bridge.run()
    r2 = exp02_fx_translation_sensitivity.run()
    r3 = exp03_ic_elimination_audit.run()
    r4 = exp04_sql_conservation_parity.run()
    s1 = r1["summary"]
    assert isinstance(s1, dict)
    print(
        f"exp01: raw=${s1['raw_ebitda_usd']:,.2f} canonical=${s1['canonical_ebitda_usd']:,.2f} "
        f"gross_abs=${r1['gross_abs_distortion_usd']:,.2f}"
    )
    print(f"exp02: fx_shock_levels={len(r2['rows'])}")  # type: ignore[arg-type]
    print(f"exp03: ic_plug=${r3['ic_imbalance_plug_usd']:+,.2f}")
    print(f"exp04: rows={r4['rows_persisted']} max_drift=${r4['max_abs_drift_usd']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
