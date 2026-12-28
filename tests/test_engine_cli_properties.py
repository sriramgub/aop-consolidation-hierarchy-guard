"""Property, engine, FX sensitivity, and CLI tests for aop_guard."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import aop_guard
import aop_guard.__main__ as pkg_main
from aop_guard.cli import main as cli_main
from aop_guard.engine import run_consolidation_audit
from aop_guard.errors import HierarchyDataError


class TestConsolidationEngineAndCLI(unittest.TestCase):
    def test_package_exports_and_main_callable(self) -> None:
        self.assertTrue(callable(aop_guard.run_consolidation_audit))
        self.assertTrue(callable(pkg_main.main))

    def test_raw_mode_detects_all_five_faults_and_exact_bridge(self) -> None:
        res, lines = run_consolidation_audit(mode="raw")
        self.assertEqual(len(lines), 38)
        self.assertEqual(res.fault_count, 5)
        self.assertEqual(res.sql_conservation_drift_usd, 0.0)
        self.assertEqual(res.raw_ebitda_usd, 11359400.0)
        self.assertEqual(res.canonical_ebitda_usd, 11112100.0)
        self.assertEqual(res.total_ebitda_distortion_usd, 247300.0)

        # Algebraic conservation across all 5 faults
        fault_sum = round(sum(f.ebitda_impact_usd for f in res.faults), 2)
        self.assertEqual(fault_sum, res.total_ebitda_distortion_usd)

    def test_remediated_mode_has_zero_faults(self) -> None:
        res, _ = run_consolidation_audit(mode="remediated")
        self.assertEqual(res.fault_count, 0)
        self.assertEqual(res.sql_conservation_drift_usd, 0.0)
        self.assertEqual(res.canonical_ebitda_usd, 11112100.0)
        self.assertEqual(res.canonical_constant_py_ebitda_usd, 11043850.0)
        self.assertEqual(res.fx_translation_ebitda_impact_usd, 68250.0)

    def test_invalid_mode_raises(self) -> None:
        with self.assertRaises(HierarchyDataError):
            run_consolidation_audit(mode="invalid")

    def test_unknown_account_and_currency_raise(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bad_acct = Path(td) / "bad_acct.json"
            bad_acct.write_text(
                json.dumps(
                    {
                        "entities": [{"entity_code": "US", "region": "NA", "currency": "USD"}],
                        "submissions": [
                            {"entity_code": "US", "account_code": "NO_SUCH", "local_amount": 10.0}
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(HierarchyDataError):
                run_consolidation_audit(submissions_path=bad_acct)

            bad_ccy = Path(td) / "bad_ccy.json"
            bad_ccy.write_text(
                json.dumps(
                    {
                        "entities": [{"entity_code": "JP", "region": "APAC", "currency": "JPY"}],
                        "submissions": [
                            {
                                "entity_code": "JP",
                                "account_code": "REV_TXN_FEES",
                                "local_amount": 1000.0,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(HierarchyDataError):
                run_consolidation_audit(submissions_path=bad_ccy)

    def test_cli_exit_codes_and_json_output(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc_raw = cli_main(["audit"])
        self.assertEqual(rc_raw, 2)
        self.assertIn("Faults Detected:", buf.getvalue())

        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2):
            rc_allow = cli_main(["audit", "--allow-faults", "--json"])
        self.assertEqual(rc_allow, 0)
        parsed = json.loads(buf2.getvalue())
        self.assertEqual(parsed["fault_count"], 5)

        buf3 = io.StringIO()
        with contextlib.redirect_stdout(buf3):
            rc_rem = cli_main(["audit", "--mode", "remediated"])
        self.assertEqual(rc_rem, 0)

        buf4 = io.StringIO()
        with contextlib.redirect_stdout(buf4):
            rc_fx = cli_main(["fx-bridge", "--fx-shock-pct", "5.0"])
        self.assertEqual(rc_fx, 0)
        self.assertIn("UK-EMEA", buf4.getvalue())

        buf5 = io.StringIO()
        with contextlib.redirect_stdout(buf5):
            rc_hier = cli_main(["hierarchy"])
        self.assertEqual(rc_hier, 0)
        self.assertIn("CONTRA_SIGN_FLIP", buf5.getvalue())


class TestParameterizedFXProperties(unittest.TestCase):
    """40 parameterized property checks across FX shock curves and entity monotonicity."""


def _make_fx_shock_test(shock_pct: float) -> object:
    def _test(self: unittest.TestCase) -> None:
        res_base, _ = run_consolidation_audit(mode="remediated", fx_shock_pct=0.0)
        res_shock, _ = run_consolidation_audit(mode="remediated", fx_shock_pct=shock_pct)
        self.assertEqual(res_shock.sql_conservation_drift_usd, 0.0)
        # US-CORP is USD so its EBITDA must be invariant to non-USD FX shocks
        us_base = [e for e in res_base.entity_fx_bridge if e.entity_code == "US-CORP"][0]
        us_shock = [e for e in res_shock.entity_fx_bridge if e.entity_code == "US-CORP"][0]
        self.assertEqual(us_base.budget_ebitda_usd, us_shock.budget_ebitda_usd)
        # Positive non-USD appreciation increases consolidated USD EBITDA
        if shock_pct > 0:
            self.assertGreater(res_shock.canonical_ebitda_usd, res_base.canonical_ebitda_usd)
        elif shock_pct < 0:
            self.assertLess(res_shock.canonical_ebitda_usd, res_base.canonical_ebitda_usd)
        else:
            self.assertEqual(res_shock.canonical_ebitda_usd, res_base.canonical_ebitda_usd)

    return _test


for _idx, _shock in enumerate(range(-20, 21)):
    setattr(
        TestParameterizedFXProperties,
        f"test_fx_shock_property_{_idx:02d}",
        _make_fx_shock_test(float(_shock)),
    )


class TestParameterizedRawVsCanonicalProperties(unittest.TestCase):
    """41 parameterized property checks verifying fault conservation under FX shocks."""


def _make_raw_conservation_test(shock_pct: float) -> object:
    def _test(self: unittest.TestCase) -> None:
        res, _ = run_consolidation_audit(mode="raw", fx_shock_pct=shock_pct)
        self.assertEqual(res.fault_count, 5)
        self.assertEqual(res.sql_conservation_drift_usd, 0.0)
        fault_sum = round(sum(f.ebitda_impact_usd for f in res.faults), 2)
        self.assertAlmostEqual(fault_sum, res.total_ebitda_distortion_usd, places=1)

    return _test


for _idx, _shock in enumerate(range(-20, 21)):
    setattr(
        TestParameterizedRawVsCanonicalProperties,
        f"test_raw_fault_conservation_{_idx:02d}",
        _make_raw_conservation_test(float(_shock)),
    )


if __name__ == "__main__":
    unittest.main()
