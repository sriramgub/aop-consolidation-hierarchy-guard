# ADR-003: Reciprocal Intercompany Elimination and Plug Gate

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Sriram Gubbala

## Context

Shared-service headquarters entities (`US-CORP`) bill regional subsidiaries (`UK-EMEA`, `IN-APAC`) for enterprise platform and compliance services. In consolidated financial statements, reciprocal intercompany revenue (`REV_IC_SHARED_SVC`) and expense (`OPEX_IC_SHARED_SVC`) must eliminate to zero. When entities translate or book IC recharges asynchronously, an asymmetric IC plug leaks directly into consolidated EBITDA.

## Decision

Mark reciprocal IC accounts with `is_intercompany: true`, exclude them from canonical consolidated revenue and OpEx totals (`is_eliminated = 1`), and compute `ic_imbalance_plug_usd = ic_gross_revenue_usd - ic_gross_expense_usd`. Flag `IC_ELIMINATION_IMBALANCE` whenever `abs(ic_imbalance_plug_usd)` exceeds `max_ic_imbalance_usd` (`$1,000.00`). In the FY2026 AOP baseline, `$1,450,000.00` of IC revenue against `$1,372,500.00` of IC expense triggers an exact `+$77,500.00` elimination plug fault.

## Consequences

- **Positive:** Eliminates artificial revenue gross-up and catches unagreed cross-border IC recharge imbalances before board package publication.
- **Trade-off:** Assumes a single consolidated IC elimination pool; multi-tier sub-consolidations would require counterparty entity pair tagging.
