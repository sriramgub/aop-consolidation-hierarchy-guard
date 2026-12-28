"""Unit tests for policy configuration, domain models, and SQLite consolidation store."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from aop_guard.config import ConsolidationPolicy, FXRatePair, load_policy
from aop_guard.engine import load_hierarchy, load_submissions, run_consolidation_audit
from aop_guard.errors import HierarchyDataError, PolicyConfigError
from aop_guard.models import AccountRule
from aop_guard.sql_store import (
    build_sqlite_consolidation_store,
    query_sql_entity_fx_bridge,
    query_sql_ic_audit,
    query_sql_pnl_sections,
)


class TestConfigAndModels(unittest.TestCase):
    def test_load_default_policy_succeeds(self) -> None:
        policy = load_policy()
        self.assertEqual(policy.fiscal_year, "FY2026 AOP")
        self.assertEqual(policy.reporting_currency, "USD")
        self.assertIn("GBP", policy.fx_rates)
        self.assertIn("INR", policy.fx_rates)
        self.assertIn("SGD", policy.fx_rates)

    def test_missing_policy_file_raises(self) -> None:
        with self.assertRaises(PolicyConfigError):
            load_policy(Path("/nonexistent/policy.json"))

    def test_negative_fx_rate_raises(self) -> None:
        with self.assertRaises(PolicyConfigError):
            FXRatePair("GBP", budget=-1.2, constant_py=1.2)
        with self.assertRaises(PolicyConfigError):
            FXRatePair("GBP", budget=1.2, constant_py=0.0)

    def test_negative_thresholds_raise(self) -> None:
        fx = {"USD": FXRatePair("USD", 1.0, 1.0)}
        with self.assertRaises(PolicyConfigError):
            ConsolidationPolicy("FY26", "USD", -1.0, 100.0, 0.05, True, True, True, fx)
        with self.assertRaises(PolicyConfigError):
            ConsolidationPolicy("FY26", "USD", 10.0, 100.0, -0.01, True, True, True, fx)

    def test_missing_reporting_currency_in_fx_raises(self) -> None:
        fx = {"GBP": FXRatePair("GBP", 1.28, 1.24)}
        with self.assertRaises(PolicyConfigError):
            ConsolidationPolicy("FY26", "USD", 10.0, 100.0, 0.05, True, True, True, fx)

    def test_malformed_policy_fx_mapping_raises(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "p1.json"
            p1.write_text(json.dumps({"fx_rates": []}), encoding="utf-8")
            with self.assertRaises(PolicyConfigError):
                load_policy(p1)
            p2 = Path(td) / "p2.json"
            p2.write_text(json.dumps({"fx_rates": {"USD": "bad"}}), encoding="utf-8")
            with self.assertRaises(PolicyConfigError):
                load_policy(p2)

    def test_account_rule_validation(self) -> None:
        with self.assertRaises(HierarchyDataError):
            AccountRule("A1", "Name", "NET_REVENUE", ("NET_REVENUE",), 0, False, False)
        with self.assertRaises(HierarchyDataError):
            AccountRule("A1", "Name", "", ("NET_REVENUE",), 1, False, False)

    def test_hierarchy_and_submission_error_paths(self) -> None:
        with self.assertRaises(HierarchyDataError):
            load_hierarchy(Path("/nonexistent/hierarchy.json"))
        with self.assertRaises(HierarchyDataError):
            load_submissions(Path("/nonexistent/submissions.json"))

        with tempfile.TemporaryDirectory() as td:
            h1 = Path(td) / "h1.json"
            h1.write_text(json.dumps({"sections": {}, "accounts": []}), encoding="utf-8")
            with self.assertRaises(HierarchyDataError):
                load_hierarchy(h1)

            h2 = Path(td) / "h2.json"
            h2.write_text(
                json.dumps(
                    {
                        "sections": {"NET_REVENUE": {"ebitda_sign": 1}},
                        "accounts": [
                            {
                                "account_code": "A1",
                                "account_name": "Bad",
                                "canonical_parent": "UNKNOWN",
                                "raw_parents": [],
                                "expected_sign": 1,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(HierarchyDataError):
                load_hierarchy(h2)

            h3 = Path(td) / "h3.json"
            h3.write_text(
                json.dumps({"sections": {"NET_REVENUE": {"ebitda_sign": 1}}, "accounts": []}),
                encoding="utf-8",
            )
            with self.assertRaises(HierarchyDataError):
                load_hierarchy(h3)

            s1 = Path(td) / "s1.json"
            s1.write_text(json.dumps({"entities": [], "submissions": []}), encoding="utf-8")
            with self.assertRaises(HierarchyDataError):
                load_submissions(s1)

            s2 = Path(td) / "s2.json"
            s2.write_text(
                json.dumps(
                    {
                        "entities": [{"entity_code": "US", "region": "NA", "currency": "USD"}],
                        "submissions": [
                            {"entity_code": "BAD", "account_code": "A1", "local_amount": 10.0}
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(HierarchyDataError):
                load_submissions(s2)

            s3 = Path(td) / "s3.json"
            s3.write_text(
                json.dumps(
                    {
                        "entities": [{"entity_code": "US", "region": "NA", "currency": "USD"}],
                        "submissions": [],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(HierarchyDataError):
                load_submissions(s3)


class TestSQLStoreParity(unittest.TestCase):
    def test_sqlite_views_match_python_totals(self) -> None:
        res, lines = run_consolidation_audit(mode="remediated")
        conn = build_sqlite_consolidation_store(lines)
        try:
            sections = query_sql_pnl_sections(conn)
            entities = query_sql_entity_fx_bridge(conn)
            ic_audit = query_sql_ic_audit(conn)
        finally:
            conn.close()

        self.assertEqual(sections["NET_REVENUE"][0], res.canonical_revenue_usd)
        self.assertEqual(sections["TOTAL_COGS"][0], res.canonical_cogs_usd)
        self.assertEqual(sections["TOTAL_OPEX"][0], res.canonical_opex_usd)
        self.assertEqual(len(entities), 4)
        self.assertIn("REV_IC_SHARED_SVC", ic_audit)
        self.assertIn("OPEX_IC_SHARED_SVC", ic_audit)
        self.assertEqual(ic_audit["REV_IC_SHARED_SVC"][1], ic_audit["REV_IC_SHARED_SVC"][2])
        self.assertEqual(ic_audit["OPEX_IC_SHARED_SVC"][1], ic_audit["OPEX_IC_SHARED_SVC"][2])


if __name__ == "__main__":
    unittest.main()
