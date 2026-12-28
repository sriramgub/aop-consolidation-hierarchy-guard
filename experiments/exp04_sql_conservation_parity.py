"""Experiment 04: SQLite consolidation view parity and conservation audit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aop_guard.engine import run_consolidation_audit  # noqa: E402
from aop_guard.sql_store import (  # noqa: E402
    build_sqlite_consolidation_store,
    query_sql_pnl_sections,
)

OUT_PATH = ROOT / "experiments" / "results" / "exp04_sql_conservation_parity.json"


def run() -> dict[str, object]:
    res, lines = run_consolidation_audit(mode="remediated")
    conn = build_sqlite_consolidation_store(lines)
    try:
        sql_sections = query_sql_pnl_sections(conn)
    finally:
        conn.close()

    py_sections = {
        "NET_REVENUE": res.canonical_revenue_usd,
        "TOTAL_COGS": res.canonical_cogs_usd,
        "TOTAL_OPEX": res.canonical_opex_usd,
    }
    comparisons = []
    max_drift = 0.0
    for sec, py_val in sorted(py_sections.items()):
        sql_bud, sql_cpy, sql_eb = sql_sections[sec]
        drift = round(abs(py_val - sql_bud), 2)
        max_drift = max(max_drift, drift)
        comparisons.append(
            {
                "section": sec,
                "python_budget_usd": py_val,
                "sql_budget_usd": sql_bud,
                "sql_constant_py_usd": sql_cpy,
                "sql_ebitda_contrib_usd": sql_eb,
                "abs_drift_usd": drift,
            }
        )

    payload = {
        "experiment": "exp04_sql_conservation_parity",
        "rows_persisted": len(lines),
        "sections_checked": len(comparisons),
        "max_abs_drift_usd": round(max_drift, 2),
        "comparisons": comparisons,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    out = run()
    print(f"exp04: rows={out['rows_persisted']} max_drift=${out['max_abs_drift_usd']:.2f}")
