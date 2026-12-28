"""Experiment 02: Non-USD FX translation sensitivity sweep (-10% to +10%)."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aop_guard.engine import run_consolidation_audit  # noqa: E402

OUT_PATH = ROOT / "experiments" / "results" / "exp02_fx_translation_sensitivity.json"


def run() -> dict[str, object]:
    shocks = [-10.0, -5.0, 0.0, 5.0, 10.0]
    rows: list[dict[str, object]] = []
    baseline_entities: list[dict[str, object]] = []
    for shock in shocks:
        res, _ = run_consolidation_audit(mode="remediated", fx_shock_pct=shock)
        if shock == 0.0:
            baseline_entities = [asdict(e) for e in res.entity_fx_bridge]
        rows.append(
            {
                "fx_shock_pct": shock,
                "canonical_ebitda_usd": res.canonical_ebitda_usd,
                "constant_py_ebitda_usd": res.canonical_constant_py_ebitda_usd,
                "fx_translation_impact_usd": res.fx_translation_ebitda_impact_usd,
            }
        )
    payload = {
        "experiment": "exp02_fx_translation_sensitivity",
        "shocks_pct": shocks,
        "rows": rows,
        "baseline_entities": baseline_entities,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    out = run()
    print(f"exp02: fx_shock_levels={len(out['rows'])}")  # type: ignore[arg-type]
