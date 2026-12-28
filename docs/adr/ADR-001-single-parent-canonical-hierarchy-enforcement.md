# ADR-001: Single-Parent Canonical Hierarchy Enforcement

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Sriram Gubbala

## Context

In Oracle Hyperion, Essbase, and spreadsheet-linked Annual Operating Plan (AOP) templates, shared-service cost accounts are frequently added as shared members under two P&L parents (for example, `TOTAL_COGS` and `TOTAL_OPEX`) for departmental reporting convenience. When consolidated without a strict single-parent guard, shared accounts double-count into consolidated EBITDA while orphan cost centers dropped from regional rollups silently understate operating expenses.

## Decision

Require every leaf GL account in `data/hierarchy.json` to declare an explicit `canonical_parent` while preserving `raw_parents` for audit comparison. During `run_consolidation_audit(mode="raw")`, flag:

1. `SHARED_PARENT_DOUBLE_COUNT` whenever `len(raw_parents) > 1` (`OPEX_SHARED_CLOUD` across `US-CORP` and `UK-EMEA` double-counts `$908,800.00` into consolidated costs).
2. `ORPHAN_UNMAPPED_ACCOUNT` whenever `len(raw_parents) == 0` (`OPEX_ORPHAN_REGIONAL_IT` in `SG-APAC` drops `$285,000.00` of regional IT OpEx).

## Consequences

- **Positive:** Exposes both silent omissions and double-counted shared-service expenses before CFO sign-off.
- **Trade-off:** Departmental views that need cross-cutting allocations must query analytical tags rather than attaching a leaf account to multiple rollup parents.
