"""Typed domain models for AOP hierarchy, entity submissions, and consolidation audits."""

from __future__ import annotations

from dataclasses import dataclass

from aop_guard.errors import HierarchyDataError


@dataclass(frozen=True)
class AccountRule:
    """Chart-of-accounts mapping node for raw vs. canonical hierarchy."""

    account_code: str
    account_name: str
    canonical_parent: str
    raw_parents: tuple[str, ...]
    expected_sign: int
    is_contra: bool
    is_intercompany: bool

    def __post_init__(self) -> None:
        if self.expected_sign not in (-1, 1):
            raise HierarchyDataError(f"expected_sign for {self.account_code} must be -1 or 1.")
        if not self.canonical_parent:
            raise HierarchyDataError(f"canonical_parent missing for {self.account_code}.")


@dataclass(frozen=True)
class EntitySpec:
    """Subsidiary entity metadata."""

    entity_code: str
    region: str
    currency: str


@dataclass(frozen=True)
class SubmissionLine:
    """Single entity-account AOP submission line in local currency."""

    entity_code: str
    account_code: str
    local_amount: float


@dataclass(frozen=True)
class TranslatedLine:
    """Translated USD line stored in SQLite consolidation ledger."""

    entity_code: str
    region: str
    account_code: str
    parent_section: str
    currency: str
    local_amount: float
    budget_fx_rate: float
    constant_py_fx_rate: float
    budget_usd: float
    constant_py_usd: float
    fx_translation_impact_usd: float
    ebitda_sign: int
    is_intercompany: bool
    is_eliminated: bool


@dataclass(frozen=True)
class HierarchyFault:
    """Single detected hierarchy, sign, or intercompany consolidation fault."""

    fault_type: str
    entity_code: str
    account_code: str
    ebitda_impact_usd: float
    detail: str


@dataclass(frozen=True)
class EntityFXSummary:
    """Entity-level budget vs. constant-currency EBITDA bridge."""

    entity_code: str
    region: str
    currency: str
    budget_ebitda_usd: float
    constant_py_ebitda_usd: float
    fx_ebitda_impact_usd: float


@dataclass(frozen=True)
class ConsolidationAuditResult:
    """Complete multi-entity consolidation audit output."""

    fiscal_year: str
    mode: str
    entity_count: int
    account_count: int
    submission_line_count: int
    raw_revenue_usd: float
    raw_cogs_usd: float
    raw_opex_usd: float
    raw_ebitda_usd: float
    canonical_revenue_usd: float
    canonical_cogs_usd: float
    canonical_opex_usd: float
    canonical_ebitda_usd: float
    canonical_constant_py_ebitda_usd: float
    fx_translation_ebitda_impact_usd: float
    total_ebitda_distortion_usd: float
    shared_double_count_usd: float
    orphan_dropped_opex_usd: float
    contra_sign_flip_ebitda_impact_usd: float
    ic_gross_revenue_usd: float
    ic_gross_expense_usd: float
    ic_imbalance_plug_usd: float
    sql_conservation_drift_usd: float
    fault_count: int
    resolution_floor_pct: float
    faults: tuple[HierarchyFault, ...]
    entity_fx_bridge: tuple[EntityFXSummary, ...]
