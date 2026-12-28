"""Experiment 01: Raw vs. canonical consolidated P&L bridge and gross distortion masking."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aop_guard.engine import run_consolidation_audit  # noqa: E402

OUT_PATH = ROOT / "experiments" / "results" / "exp01_raw_vs_canonical_bridge.json"


def run() -> dict[str, object]:
    res, _ = run_consolidation_audit(mode="raw")
    gross_abs_distortion = round(sum(abs(f.ebitda_impact_usd) for f in res.faults), 2)
    payload = {
        "experiment": "exp01_raw_vs_canonical_bridge",
        "summary": asdict(res),
        "gross_abs_distortion_usd": gross_abs_distortion,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    out = run()
    s = out["summary"]
    assert isinstance(s, dict)
    print(
        f"exp01: raw=${s['raw_ebitda_usd']:,.2f} canonical=${s['canonical_ebitda_usd']:,.2f} "
        f"net_dist=${s['total_ebitda_distortion_usd']:+,.2f} "
        f"gross_abs=${out['gross_abs_distortion_usd']:,.2f}"
    )
