"""Policy and FX rate loader for AOP consolidation guard."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from aop_guard.errors import PolicyConfigError

DEFAULT_POLICY_PATH = Path(__file__).resolve().parents[2] / "config" / "policy.json"


@dataclass(frozen=True)
class FXRatePair:
    """Budget and prior-year constant-currency FX rates to reporting currency."""

    currency: str
    budget: float
    constant_py: float

    def __post_init__(self) -> None:
        if self.budget <= 0 or self.constant_py <= 0:
            raise PolicyConfigError(f"FX rates for {self.currency} must be strictly positive.")


@dataclass(frozen=True)
class ConsolidationPolicy:
    """Validated consolidation control thresholds and FX table."""

    fiscal_year: str
    reporting_currency: str
    max_ic_imbalance_usd: float
    max_ebitda_distortion_usd: float
    max_sql_drift_usd: float
    require_zero_orphans: bool
    require_zero_shared_double_counts: bool
    require_zero_contra_sign_flips: bool
    fx_rates: dict[str, FXRatePair]

    def __post_init__(self) -> None:
        if self.max_ic_imbalance_usd < 0 or self.max_ebitda_distortion_usd < 0:
            raise PolicyConfigError("Variance thresholds cannot be negative.")
        if self.max_sql_drift_usd < 0:
            raise PolicyConfigError("SQL drift threshold cannot be negative.")
        if self.reporting_currency not in self.fx_rates:
            raise PolicyConfigError(
                f"Reporting currency {self.reporting_currency} missing from fx_rates."
            )


def load_policy(path: Path | None = None) -> ConsolidationPolicy:
    """Load and validate consolidation policy JSON."""
    target = path if path is not None else DEFAULT_POLICY_PATH
    if not target.exists():
        raise PolicyConfigError(f"Policy file not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    fx_raw = raw.get("fx_rates")
    if not isinstance(fx_raw, dict) or not fx_raw:
        raise PolicyConfigError("Policy fx_rates must be a non-empty mapping.")

    fx_rates: dict[str, FXRatePair] = {}
    for ccy, pair in fx_raw.items():
        if not isinstance(pair, dict):
            raise PolicyConfigError(f"FX entry for {ccy} must be an object.")
        fx_rates[str(ccy)] = FXRatePair(
            currency=str(ccy),
            budget=float(pair["budget"]),
            constant_py=float(pair["constant_py"]),
        )

    return ConsolidationPolicy(
        fiscal_year=str(raw["fiscal_year"]),
        reporting_currency=str(raw["reporting_currency"]),
        max_ic_imbalance_usd=float(raw["max_ic_imbalance_usd"]),
        max_ebitda_distortion_usd=float(raw["max_ebitda_distortion_usd"]),
        max_sql_drift_usd=float(raw["max_sql_drift_usd"]),
        require_zero_orphans=bool(raw["require_zero_orphans"]),
        require_zero_shared_double_counts=bool(raw["require_zero_shared_double_counts"]),
        require_zero_contra_sign_flips=bool(raw["require_zero_contra_sign_flips"]),
        fx_rates=fx_rates,
    )
