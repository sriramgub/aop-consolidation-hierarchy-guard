"""Experiment 03: Intercompany elimination balance and asymmetric plug audit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aop_guard.engine import run_consolidation_audit  # noqa: E402
from aop_guard.sql_store import build_sqlite_consolidation_store, query_sql_ic_audit  # noqa: E402

OUT_PATH = ROOT / "experiments" / "results" / "exp03_ic_elimination_audit.json"


def run() -> dict[str, object]:
    res, lines = run_consolidation_audit(mode="raw")
    conn = build_sqlite_consolidation_store(lines)
    try:
        sql_ic = query_sql_ic_audit(conn)
    finally:
        conn.close()

    ic_accounts = [
        {
            "account_code": acct,
            "line_count": cnt,
            "gross_ic_usd": gross,
            "eliminated_ic_usd": elim,
        }
        for acct, (cnt, gross, elim) in sorted(sql_ic.items())
    ]
    payload = {
        "experiment": "exp03_ic_elimination_audit",
        "ic_gross_revenue_usd": res.ic_gross_revenue_usd,
        "ic_gross_expense_usd": res.ic_gross_expense_usd,
        "ic_imbalance_plug_usd": res.ic_imbalance_plug_usd,
        "ic_accounts": ic_accounts,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    out = run()
    print(f"exp03: ic_plug=${out['ic_imbalance_plug_usd']:+,.2f}")
