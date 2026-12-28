"""Command-line interface for AOP consolidation hierarchy guard."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from aop_guard.config import load_policy
from aop_guard.engine import run_consolidation_audit


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aop-guard",
        description="Multi-entity AOP consolidation, hierarchy guard, and FX bridge CLI.",
    )
    parser.add_argument("--policy", type=Path, default=None, help="Path to policy JSON.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Run consolidation hierarchy and IC audit.")
    p_audit.add_argument(
        "--mode",
        choices=("raw", "remediated"),
        default="raw",
        help="Audit raw submission (exits 2 on faults) or remediated canonical rollup.",
    )
    p_audit.add_argument(
        "--allow-faults",
        action="store_true",
        help="Exit 0 even when consolidation faults are detected.",
    )
    p_audit.add_argument("--fx-shock-pct", type=float, default=0.0, help="Non-USD FX shock %.")
    p_audit.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")

    p_fx = sub.add_parser("fx-bridge", help="Print entity-level Budget vs. Constant-FX bridge.")
    p_fx.add_argument("--fx-shock-pct", type=float, default=0.0, help="Non-USD FX shock %.")

    sub.add_parser("hierarchy", help="Print detected hierarchy, sign, and IC faults.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    policy = load_policy(args.policy) if args.policy is not None else load_policy()

    if args.command == "audit":
        res, _ = run_consolidation_audit(
            mode=args.mode,
            policy=policy,
            fx_shock_pct=args.fx_shock_pct,
        )
        if args.as_json:
            print(json.dumps(asdict(res), indent=2))
        else:
            print(f"AOP Consolidation Guard | {res.fiscal_year} | mode={res.mode}")
            print(
                f"Entities: {res.entity_count} | Accounts: {res.account_count} | "
                f"Lines: {res.submission_line_count} (floor {res.resolution_floor_pct:.2f}%)"
            )
            print(f"Raw Consolidated EBITDA:       ${res.raw_ebitda_usd:>14,.2f}")
            print(f"Canonical Consolidated EBITDA: ${res.canonical_ebitda_usd:>14,.2f}")
            print(f"Total EBITDA Distortion:       ${res.total_ebitda_distortion_usd:>+14,.2f}")
            print(f"Constant-FX EBITDA (PY FX):    ${res.canonical_constant_py_ebitda_usd:>14,.2f}")
            fx_imp = res.fx_translation_ebitda_impact_usd
            print(f"Pure FX Translation Impact:    ${fx_imp:>+14,.2f}")
            print(f"IC Elimination Plug:           ${res.ic_imbalance_plug_usd:>+14,.2f}")
            print(f"SQLite Conservation Drift:     ${res.sql_conservation_drift_usd:>14,.2f}")
            print(f"Faults Detected:               {res.fault_count}")
        if res.fault_count > 0 and not args.allow_faults:
            return 2
        return 0

    if args.command == "fx-bridge":
        res, _ = run_consolidation_audit(
            mode="remediated",
            policy=policy,
            fx_shock_pct=args.fx_shock_pct,
        )
        print(f"Entity FX Translation Bridge | {res.fiscal_year} | shock={args.fx_shock_pct:+.1f}%")
        hdr = (
            f"{'Entity':<10} {'CCY':<5} {'Budget EBITDA':>16} "
            f"{'Const-PY EBITDA':>17} {'FX Impact':>14}"
        )
        print(hdr)
        for ent in res.entity_fx_bridge:
            print(
                f"{ent.entity_code:<10} {ent.currency:<5} "
                f"${ent.budget_ebitda_usd:>15,.2f} "
                f"${ent.constant_py_ebitda_usd:>16,.2f} "
                f"${ent.fx_ebitda_impact_usd:>+13,.2f}"
            )
        return 0

    if args.command == "hierarchy":
        res, _ = run_consolidation_audit(mode="raw", policy=policy)
        print(f"Hierarchy & IC Fault Diagnostics | {res.fault_count} fault(s)")
        for idx, flt in enumerate(res.faults, 1):
            print(
                f"{idx}. [{flt.fault_type}] {flt.entity_code} / {flt.account_code} "
                f"(EBITDA impact: ${flt.ebitda_impact_usd:+,.2f})"
            )
            print(f"   {flt.detail}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
