# ADR-004: Dual-Rate FX Translation (Budget FX vs. Constant Prior-Year FX)

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Sriram Gubbala

## Context

When consolidating USD, GBP, INR, and SGD subsidiaries, executives need to separate genuine operational growth from currency translation tailwinds or headwinds. Reporting only translated Budget-FX USD hides whether regional EBITDA moved due to business execution or exchange-rate shifts.

## Decision

Translate every subsidiary line twice inside `run_consolidation_audit()`:

1. At `budget` FX rates (`GBP 1.2800`, `INR 0.0118`, `SGD 0.7500`) to produce `budget_usd`.
2. At `constant_py` prior-year FX rates (`GBP 1.2400`, `INR 0.0121`, `SGD 0.7350`) to produce `constant_py_usd`.

Persist `fx_translation_impact_usd = budget_usd - constant_py_usd` on every row and expose an interactive `fx_shock_pct` sweep (`-10%` to `+10%`) for non-USD currencies while holding `US-CORP` invariant.

## Consequences

- **Positive:** Isolates `+$68,250.00` of pure FX translation tailwind (`+$87,600.00` GBP and `+$25,050.00` SGD partly offset by `-$44,400.00` INR) against `$11,043,850.00` constant-currency EBITDA.
- **Trade-off:** Uses a single annual average FX rate per currency rather than 12 monthly spot-rate curves.
