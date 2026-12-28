"""SQLite consolidation ledger and rollup parity verification."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from aop_guard.models import TranslatedLine

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "sql" / "aop_consolidation_schema.sql"


def build_sqlite_consolidation_store(lines: list[TranslatedLine]) -> sqlite3.Connection:
    """Create in-memory SQLite store and load translated AOP lines."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.executemany(
        "INSERT INTO aop_translated_lines "
        "(entity_code, region, account_code, parent_section, currency, local_amount, "
        "budget_fx_rate, constant_py_fx_rate, budget_usd, constant_py_usd, "
        "fx_translation_impact_usd, ebitda_sign, is_intercompany, is_eliminated) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                ln.entity_code,
                ln.region,
                ln.account_code,
                ln.parent_section,
                ln.currency,
                ln.local_amount,
                ln.budget_fx_rate,
                ln.constant_py_fx_rate,
                ln.budget_usd,
                ln.constant_py_usd,
                ln.fx_translation_impact_usd,
                ln.ebitda_sign,
                1 if ln.is_intercompany else 0,
                1 if ln.is_eliminated else 0,
            )
            for ln in lines
        ],
    )
    conn.commit()
    return conn


def query_sql_pnl_sections(conn: sqlite3.Connection) -> dict[str, tuple[float, float, float]]:
    """Query consolidated P&L sections: (net_budget_usd, net_constant_py_usd, ebitda_contrib)."""
    cur = conn.cursor()
    cur.execute(
        "SELECT parent_section, net_budget_usd, net_constant_py_usd, ebitda_contribution_usd "
        "FROM vw_consolidated_pnl"
    )
    return {
        str(sec): (float(bud), float(cpy), float(eb))
        for sec, bud, cpy, eb in cur.fetchall()
    }


def query_sql_entity_fx_bridge(conn: sqlite3.Connection) -> dict[str, tuple[float, float, float]]:
    """Query entity FX bridge: (budget_ebitda_usd, constant_py_ebitda_usd, fx_impact_usd)."""
    cur = conn.cursor()
    cur.execute(
        "SELECT entity_code, budget_ebitda_usd, constant_py_ebitda_usd, fx_ebitda_impact_usd "
        "FROM vw_entity_fx_bridge"
    )
    return {
        str(ent): (float(bud), float(cpy), float(fx))
        for ent, bud, cpy, fx in cur.fetchall()
    }


def query_sql_ic_audit(conn: sqlite3.Connection) -> dict[str, tuple[int, float, float]]:
    """Query intercompany accounts: (line_count, gross_ic_usd, eliminated_ic_usd)."""
    cur = conn.cursor()
    cur.execute(
        "SELECT account_code, line_count, gross_ic_usd, eliminated_ic_usd "
        "FROM vw_ic_elimination_audit"
    )
    return {
        str(acct): (int(cnt), float(gross), float(elim))
        for acct, cnt, gross, elim in cur.fetchall()
    }
