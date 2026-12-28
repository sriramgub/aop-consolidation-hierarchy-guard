# ADR-005: SQLite Consolidation Ledger Parity and Gross Distortion Masking

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Sriram Gubbala

## Context

In multi-entity consolidations, offsetting errors routinely cancel out in net EBITDA: a `-$908,800.00` double-counted cloud expense partially cancels `+$793,600.00` of contra-revenue sign-flips, `+$285,000.00` of dropped orphan IT OpEx, and `+$77,500.00` of IC plug, leaving a seemingly modest `+$247,300.00` net EBITDA difference while concealing `$2,064,900.00` of gross absolute misstatements.

## Decision

Report both net EBITDA distortion (`+$247,300.00`) and gross absolute masked distortion (`$2,064,900.00`) alongside the discrete line-item resolution floor (`1/38 = 2.63%`). Persist all 38 canonical translated lines into SQLite (`sql/aop_consolidation_schema.sql`) and enforce a `$0.05` maximum conservation drift gate across `vw_consolidated_pnl`, `vw_entity_fx_bridge`, and `vw_ic_elimination_audit`.

## Consequences

- **Positive:** Guarantees exact `$0.00` parity between Python consolidation totals and relational SQL views while preventing net-error cancellation from hiding severe P&L classification errors.
- **Trade-off:** Adds an in-memory SQLite build step on every audit invocation (~2 ms runtime overhead).
