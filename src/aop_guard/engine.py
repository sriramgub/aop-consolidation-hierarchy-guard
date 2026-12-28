"""Core multi-entity AOP consolidation, hierarchy audit, IC elimination, and FX bridge engine."""

from __future__ import annotations

import json
from pathlib import Path

from aop_guard.config import ConsolidationPolicy, load_policy
from aop_guard.errors import HierarchyDataError
from aop_guard.models import (
    AccountRule,
    ConsolidationAuditResult,
    EntityFXSummary,
    EntitySpec,
    HierarchyFault,
    SubmissionLine,
    TranslatedLine,
)
from aop_guard.sql_store import (
    build_sqlite_consolidation_store,
    query_sql_entity_fx_bridge,
    query_sql_pnl_sections,
)

DEFAULT_HIERARCHY_PATH = Path(__file__).resolve().parents[2] / "data" / "hierarchy.json"
DEFAULT_SUBMISSIONS_PATH = Path(__file__).resolve().parents[2] / "data" / "aop_submissions.json"


def load_hierarchy(
    path: Path | None = None,
) -> tuple[dict[str, int], dict[str, AccountRule]]:
    """Load P&L section signs and account mapping rules."""
    target = path if path is not None else DEFAULT_HIERARCHY_PATH
    if not target.exists():
        raise HierarchyDataError(f"Hierarchy file not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    sections = {
        str(k): int(v["ebitda_sign"])
        for k, v in raw.get("sections", {}).items()
    }
    if not sections:
        raise HierarchyDataError("Hierarchy sections cannot be empty.")

    accounts: dict[str, AccountRule] = {}
    for item in raw.get("accounts", []):
        rule = AccountRule(
            account_code=str(item["account_code"]),
            account_name=str(item["account_name"]),
            canonical_parent=str(item["canonical_parent"]),
            raw_parents=tuple(str(p) for p in item.get("raw_parents", [])),
            expected_sign=int(item["expected_sign"]),
            is_contra=bool(item.get("is_contra", False)),
            is_intercompany=bool(item.get("is_intercompany", False)),
        )
        if rule.canonical_parent not in sections:
            raise HierarchyDataError(
                f"Account {rule.account_code} maps to unknown section {rule.canonical_parent}."
            )
        accounts[rule.account_code] = rule
    if not accounts:
        raise HierarchyDataError("Hierarchy accounts list cannot be empty.")
    return sections, accounts


def load_submissions(
    path: Path | None = None,
) -> tuple[dict[str, EntitySpec], list[SubmissionLine]]:
    """Load subsidiary entities and local-currency AOP submission lines."""
    target = path if path is not None else DEFAULT_SUBMISSIONS_PATH
    if not target.exists():
        raise HierarchyDataError(f"Submissions file not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    entities: dict[str, EntitySpec] = {}
    for item in raw.get("entities", []):
        ent = EntitySpec(
            entity_code=str(item["entity_code"]),
            region=str(item["region"]),
            currency=str(item["currency"]),
        )
        entities[ent.entity_code] = ent
    if not entities:
        raise HierarchyDataError("Submissions must include at least one entity.")

    lines: list[SubmissionLine] = []
    for row in raw.get("submissions", []):
        ent_code = str(row["entity_code"])
        if ent_code not in entities:
            raise HierarchyDataError(f"Unknown entity_code in submission: {ent_code}")
        lines.append(
            SubmissionLine(
                entity_code=ent_code,
                account_code=str(row["account_code"]),
                local_amount=float(row["local_amount"]),
            )
        )
    if not lines:
        raise HierarchyDataError("Submissions list cannot be empty.")
    return entities, lines


def run_consolidation_audit(
    mode: str = "raw",
    policy: ConsolidationPolicy | None = None,
    hierarchy_path: Path | None = None,
    submissions_path: Path | None = None,
    fx_shock_pct: float = 0.0,
) -> tuple[ConsolidationAuditResult, list[TranslatedLine]]:
    """Run raw vs. canonical AOP consolidation, IC elimination, FX bridge, and SQL parity audit."""
    if mode not in ("raw", "remediated"):
        raise HierarchyDataError(f"Unsupported audit mode: {mode}")

    active_policy = policy if policy is not None else load_policy()
    sections, accounts = load_hierarchy(hierarchy_path)
    entities, submissions = load_submissions(submissions_path)

    raw_sec_totals: dict[str, float] = {s: 0.0 for s in sections}
    canon_sec_totals: dict[str, float] = {s: 0.0 for s in sections}
    canon_sec_cpy: dict[str, float] = {s: 0.0 for s in sections}

    faults: list[HierarchyFault] = []
    translated_lines: list[TranslatedLine] = []

    shared_double_count_usd = 0.0
    orphan_dropped_opex_usd = 0.0
    contra_sign_flip_ebitda_impact_usd = 0.0
    ic_gross_revenue_usd = 0.0
    ic_gross_expense_usd = 0.0

    for sub in submissions:
        if sub.account_code not in accounts:
            raise HierarchyDataError(f"Unknown account_code in submission: {sub.account_code}")
        rule = accounts[sub.account_code]
        ent = entities[sub.entity_code]
        if ent.currency not in active_policy.fx_rates:
            raise HierarchyDataError(f"Missing FX rate for currency {ent.currency}")

        fx_pair = active_policy.fx_rates[ent.currency]
        shock_mult = 1.0 if ent.currency == active_policy.reporting_currency else (
            1.0 + fx_shock_pct / 100.0
        )
        eff_budget_fx = fx_pair.budget * shock_mult
        raw_usd = round(sub.local_amount * eff_budget_fx, 2)
        cpy_usd = round(sub.local_amount * fx_pair.constant_py, 2)

        # 1. Raw rollup simulation (reproduces Essbase/spreadsheet hierarchy & IC bugs)
        if not rule.raw_parents:
            orphan_dropped_opex_usd = round(orphan_dropped_opex_usd + abs(raw_usd), 2)
            if mode == "raw":
                faults.append(
                    HierarchyFault(
                        fault_type="ORPHAN_UNMAPPED_ACCOUNT",
                        entity_code=sub.entity_code,
                        account_code=sub.account_code,
                        ebitda_impact_usd=round(abs(raw_usd), 2),
                        detail=(
                            f"Account {sub.account_code} has zero raw parents; "
                            f"${abs(raw_usd):,.2f} dropped from naive consolidation."
                        ),
                    )
                )
        else:
            for parent in rule.raw_parents:
                raw_sec_totals[parent] = round(raw_sec_totals[parent] + raw_usd, 2)
            if len(rule.raw_parents) > 1:
                extra_copies = len(rule.raw_parents) - 1
                dup_amt = round(abs(raw_usd) * extra_copies, 2)
                shared_double_count_usd = round(shared_double_count_usd + dup_amt, 2)
                if mode == "raw":
                    faults.append(
                        HierarchyFault(
                            fault_type="SHARED_PARENT_DOUBLE_COUNT",
                            entity_code=sub.entity_code,
                            account_code=sub.account_code,
                            ebitda_impact_usd=round(-dup_amt, 2),
                            detail=(
                                f"Account {sub.account_code} attached to {len(rule.raw_parents)} "
                                f"parents {list(rule.raw_parents)}; double-counted ${dup_amt:,.2f}."
                            ),
                        )
                    )

        # 2. Contra-account sign check and canonical correction
        canon_local = sub.local_amount
        if rule.is_contra and sub.local_amount > 0:
            canon_local = -abs(sub.local_amount)
            sign_impact = round(2.0 * abs(raw_usd), 2)
            contra_sign_flip_ebitda_impact_usd = round(
                contra_sign_flip_ebitda_impact_usd + sign_impact, 2
            )
            if mode == "raw":
                faults.append(
                    HierarchyFault(
                        fault_type="CONTRA_SIGN_FLIP",
                        entity_code=sub.entity_code,
                        account_code=sub.account_code,
                        ebitda_impact_usd=sign_impact,
                        detail=(
                            f"Contra-revenue {sub.account_code} submitted positive "
                            f"(${raw_usd:,.2f}); inflates EBITDA by ${sign_impact:,.2f}."
                        ),
                    )
                )

        canon_budget_usd = round(canon_local * eff_budget_fx, 2)
        canon_cpy_usd = round(canon_local * fx_pair.constant_py, 2)
        fx_impact_usd = round(canon_budget_usd - canon_cpy_usd, 2)

        # 3. Track intercompany gross balances
        if rule.is_intercompany:
            if rule.canonical_parent == "NET_REVENUE":
                ic_gross_revenue_usd = round(ic_gross_revenue_usd + canon_budget_usd, 2)
            else:
                ic_gross_expense_usd = round(ic_gross_expense_usd + canon_budget_usd, 2)

        ebitda_sign = sections[rule.canonical_parent]
        is_eliminated = rule.is_intercompany

        if not is_eliminated:
            canon_sec_totals[rule.canonical_parent] = round(
                canon_sec_totals[rule.canonical_parent] + canon_budget_usd, 2
            )
            canon_sec_cpy[rule.canonical_parent] = round(
                canon_sec_cpy[rule.canonical_parent] + canon_cpy_usd, 2
            )

        translated_lines.append(
            TranslatedLine(
                entity_code=sub.entity_code,
                region=ent.region,
                account_code=sub.account_code,
                parent_section=rule.canonical_parent,
                currency=ent.currency,
                local_amount=canon_local,
                budget_fx_rate=round(eff_budget_fx, 6),
                constant_py_fx_rate=fx_pair.constant_py,
                budget_usd=canon_budget_usd,
                constant_py_usd=canon_cpy_usd,
                fx_translation_impact_usd=fx_impact_usd,
                ebitda_sign=ebitda_sign,
                is_intercompany=rule.is_intercompany,
                is_eliminated=is_eliminated,
            )
        )

    # 4. Intercompany elimination imbalance check
    ic_imbalance_plug_usd = round(ic_gross_revenue_usd - ic_gross_expense_usd, 2)
    if mode == "raw" and abs(ic_imbalance_plug_usd) > active_policy.max_ic_imbalance_usd:
        faults.append(
            HierarchyFault(
                fault_type="IC_ELIMINATION_IMBALANCE",
                entity_code="CONSOLIDATED",
                account_code="REV_IC_SHARED_SVC / OPEX_IC_SHARED_SVC",
                ebitda_impact_usd=ic_imbalance_plug_usd,
                detail=(
                    f"IC Revenue (${ic_gross_revenue_usd:,.2f}) exceeds IC Expense "
                    f"(${ic_gross_expense_usd:,.2f}) by ${ic_imbalance_plug_usd:,.2f}."
                ),
            )
        )

    raw_rev = round(raw_sec_totals["NET_REVENUE"], 2)
    raw_cogs = round(raw_sec_totals["TOTAL_COGS"], 2)
    raw_opex = round(raw_sec_totals["TOTAL_OPEX"], 2)
    raw_ebitda = round(raw_rev - raw_cogs - raw_opex, 2)

    canon_rev = round(canon_sec_totals["NET_REVENUE"], 2)
    canon_cogs = round(canon_sec_totals["TOTAL_COGS"], 2)
    canon_opex = round(canon_sec_totals["TOTAL_OPEX"], 2)
    canon_ebitda = round(canon_rev - canon_cogs - canon_opex, 2)

    canon_cpy_ebitda = round(
        canon_sec_cpy["NET_REVENUE"]
        - canon_sec_cpy["TOTAL_COGS"]
        - canon_sec_cpy["TOTAL_OPEX"],
        2,
    )
    fx_ebitda_impact = round(canon_ebitda - canon_cpy_ebitda, 2)
    total_ebitda_distortion = round(raw_ebitda - canon_ebitda, 2)

    # 5. Persist canonical translated ledger into SQLite and verify zero conservation drift
    conn = build_sqlite_consolidation_store(translated_lines)
    try:
        sql_sections = query_sql_pnl_sections(conn)
        sql_entities = query_sql_entity_fx_bridge(conn)
    finally:
        conn.close()

    max_drift = 0.0
    for sec_name, py_val in canon_sec_totals.items():
        sql_bud, _, _ = sql_sections.get(sec_name, (0.0, 0.0, 0.0))
        max_drift = max(max_drift, round(abs(py_val - sql_bud), 2))
    sql_ebitda = round(sum(v[2] for v in sql_sections.values()), 2)
    max_drift = max(max_drift, round(abs(canon_ebitda - sql_ebitda), 2))

    if max_drift > active_policy.max_sql_drift_usd:
        faults.append(
            HierarchyFault(
                fault_type="SQL_CONSERVATION_DRIFT",
                entity_code="CONSOLIDATED",
                account_code="ALL",
                ebitda_impact_usd=max_drift,
                detail=f"SQLite rollup drifted from Python totals by ${max_drift:,.2f}.",
            )
        )

    entity_fx_summaries: list[EntityFXSummary] = []
    for ent_code in sorted(entities):
        ent = entities[ent_code]
        bud_eb, cpy_eb, fx_eb = sql_entities.get(ent_code, (0.0, 0.0, 0.0))
        entity_fx_summaries.append(
            EntityFXSummary(
                entity_code=ent.entity_code,
                region=ent.region,
                currency=ent.currency,
                budget_ebitda_usd=bud_eb,
                constant_py_ebitda_usd=cpy_eb,
                fx_ebitda_impact_usd=fx_eb,
            )
        )

    resolution_floor = round(100.0 / len(submissions), 2)
    result = ConsolidationAuditResult(
        fiscal_year=active_policy.fiscal_year,
        mode=mode,
        entity_count=len(entities),
        account_count=len(accounts),
        submission_line_count=len(submissions),
        raw_revenue_usd=raw_rev,
        raw_cogs_usd=raw_cogs,
        raw_opex_usd=raw_opex,
        raw_ebitda_usd=raw_ebitda,
        canonical_revenue_usd=canon_rev,
        canonical_cogs_usd=canon_cogs,
        canonical_opex_usd=canon_opex,
        canonical_ebitda_usd=canon_ebitda,
        canonical_constant_py_ebitda_usd=canon_cpy_ebitda,
        fx_translation_ebitda_impact_usd=fx_ebitda_impact,
        total_ebitda_distortion_usd=total_ebitda_distortion,
        shared_double_count_usd=shared_double_count_usd,
        orphan_dropped_opex_usd=orphan_dropped_opex_usd,
        contra_sign_flip_ebitda_impact_usd=contra_sign_flip_ebitda_impact_usd,
        ic_gross_revenue_usd=ic_gross_revenue_usd,
        ic_gross_expense_usd=ic_gross_expense_usd,
        ic_imbalance_plug_usd=ic_imbalance_plug_usd,
        sql_conservation_drift_usd=round(max_drift, 2),
        fault_count=len(faults),
        resolution_floor_pct=resolution_floor,
        faults=tuple(faults),
        entity_fx_bridge=tuple(entity_fx_summaries),
    )
    return result, translated_lines
