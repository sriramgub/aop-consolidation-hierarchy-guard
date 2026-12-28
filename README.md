<p align="center">
  <img src="docs/banner.svg" alt="AOP Consolidation Hierarchy Guard Banner" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/sriramgubbala/aop-consolidation-hierarchy-guard/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-Python%203.11--3.13-4F6F52?style=flat-square" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/Tests-97%20passed-2D6A4F?style=flat-square" alt="Tests" />
  <img src="https://img.shields.io/badge/Coverage-99.43%25-6B8E63?style=flat-square" alt="Coverage" />
  <img src="https://img.shields.io/badge/SQL%20Drift-%240.00-213124?style=flat-square" alt="SQL Drift" />
  <a href="https://sriramgubbala.github.io/aop-consolidation-hierarchy-guard/"><img src="https://img.shields.io/badge/Explorer-Live%20Pages-4F6F52?style=flat-square" alt="Interactive Explorer" /></a>
</p>

# AOP Consolidation Hierarchy Guard

A deterministic multi-entity Annual Operating Plan (AOP) consolidation validator in Python 3.11+ and SQLite that detects Essbase/Hyperion-style hierarchy defects, enforces reciprocal intercompany eliminations, separates operational EBITDA from multi-currency FX translation effects, and verifies `$0.00` relational ledger parity.

## Why Offsetting Consolidation Errors Escape Executive Reviews

Across 4 regional subsidiaries (`US-CORP` in USD, `UK-EMEA` in GBP, `IN-APAC` in INR, and `SG-APAC` in SGD) covering 12 GL accounts and 38 local-currency submission lines, the raw FY2026 AOP consolidation reports **$11,359,400.00** in EBITDA compared to the remediated canonical EBITDA of **$11,112,100.00**.

At first glance, the net EBITDA discrepancy appears to be **+$247,300.00** (+2.2%). In reality, five offsetting structural faults cancel each other out in the net total while masking **$2,064,900.00** of gross absolute misstatements across P&L sections:

1. **Shared-Parent Double-Count (-$908,800.00):** `OPEX_SHARED_CLOUD` is attached to two rollup parents (`TOTAL_COGS` and `TOTAL_OPEX`), double-counting `$640,000.00` in `US-CORP` and `$268,800.00` in `UK-EMEA` (`$908,800.00` total cost overstatement).
2. **Contra-Revenue Sign-Flip (+$793,600.00):** `UK-EMEA` submitted client volume rebates (`REV_CONTRA_REBATES`) as a positive `GBP 310,000.00` (`$396,800.00`) instead of a negative contra credit, creating a `2x` EBITDA overstatement of **$793,600.00**.
3. **Orphan Unmapped Account (+$285,000.00):** `SG-APAC` submitted `SGD 380,000.00` (`$285,000.00`) under `OPEX_ORPHAN_REGIONAL_IT`, which has zero raw parent mappings and silently drops out of the naive consolidated rollup.
4. **Asymmetric Intercompany Plug (+$77,500.00):** `US-CORP` booked `$1,450,000.00` in `REV_IC_SHARED_SVC` against `$1,372,500.00` of combined `OPEX_IC_SHARED_SVC` across `UK-EMEA` and `IN-APAC`, leaving an uneliminated IC imbalance plug of **$77,500.00**.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="AOP Consolidation Hierarchy Guard Architecture" width="100%" />
</p>

Every run translates all 38 subsidiary lines at both Budget FX and Constant Prior-Year FX, loads the canonical ledger into SQLite (`sql/aop_consolidation_schema.sql`), and verifies **$0.00** conservation drift across `vw_consolidated_pnl`, `vw_entity_fx_bridge`, and `vw_ic_elimination_audit`.

## Verified Metrics & Consolidation Bridge

| Metric | Measured Value | Governance Control |
| --- | ---: | --- |
| Subsidiaries / Accounts / Lines | 4 / 12 / 38 | Discrete resolution floor: `2.63%` (`1/38`) |
| Raw Consolidated EBITDA | $11,359,400.00 | Includes 5 unguarded hierarchy & IC faults |
| Canonical Consolidated EBITDA | $11,112,100.00 | Single-parent, sign-normalized, IC-eliminated |
| Net EBITDA Distortion | +$247,300.00 | Exact algebraic sum of all 5 detected faults |
| Gross Absolute Masked Distortion | $2,064,900.00 | Sum of absolute fault magnitudes |
| Shared-Parent Double-Count | $908,800.00 | `OPEX_SHARED_CLOUD` under COGS + OpEx |
| Contra-Revenue Sign-Flip Impact | $793,600.00 | `2x` swing on `UK-EMEA` rebates |
| Orphan Dropped OpEx | $285,000.00 | Unmapped `SG-APAC` regional IT support |
| Intercompany Elimination Plug | $77,500.00 | `$1,450,000.00` IC Rev vs. `$1,372,500.00` IC Exp |
| Constant Prior-Year FX EBITDA | $11,043,850.00 | Operational baseline at prior-year FX |
| Pure FX Translation Impact | +$68,250.00 | GBP & SGD tailwinds partly offset by INR |
| SQLite Conservation Drift | $0.00 | Reconciled across 3 SQL views and 4 entities |
| Test Suite & Coverage | 97 tests / 99.43% | Zero external runtime dependencies |

<p align="center">
  <img src="docs/charts/ebitda_distortion_waterfall.png" alt="EBITDA Distortion Waterfall Chart" width="92%" />
</p>

## Multi-Entity FX Translation Bridge & Sensitivity Sweep

Translating each subsidiary at both FY2026 Budget FX and Constant Prior-Year FX isolates **+$68,250.00** of pure currency translation tailwind:

| Entity | Region | Currency | Budget FX EBITDA | Constant-PY FX EBITDA | Pure FX Impact |
| --- | --- | --- | ---: | ---: | ---: |
| `US-CORP` | NA | USD | $5,310,000.00 | $5,310,000.00 | +$0.00 |
| `UK-EMEA` | EMEA | GBP | $2,803,200.00 | $2,715,600.00 | +$87,600.00 |
| `IN-APAC` | APAC | INR | $1,746,400.00 | $1,790,800.00 | -$44,400.00 |
| `SG-APAC` | APAC | SGD | $1,252,500.00 | $1,227,450.00 | +$25,050.00 |
| **Total** | **Global** | **USD** | **$11,112,100.00** | **$11,043,850.00** | **+$68,250.00** |

Sweeping non-USD exchange rates from `-10%` (**$10,531,890.00** consolidated EBITDA) to `+10%` (**$11,692,310.00** consolidated EBITDA) quantifies a `$580,210.00` EBITDA swing per 10% non-USD currency move while `US-CORP` remains invariant.

<p align="center">
  <img src="docs/charts/entity_fx_bridge.png" alt="Entity FX Translation Bridge Chart" width="92%" />
</p>

<p align="center">
  <img src="docs/charts/fx_shock_sensitivity.png" alt="Non-USD FX Shock Sensitivity Curve" width="92%" />
</p>

## CLI Quickstart & Exit Codes

```bash
# Run policy-gated raw consolidation audit (exits 2 on detected faults)
PYTHONPATH=src python3 -m aop_guard audit

# Run remediated canonical consolidation (exits 0)
PYTHONPATH=src python3 -m aop_guard audit --mode remediated

# Print full hierarchy, sign, and IC fault diagnostics
PYTHONPATH=src python3 -m aop_guard hierarchy

# Print multi-entity Budget vs. Constant-PY FX bridge (optional --fx-shock-pct)
PYTHONPATH=src python3 -m aop_guard fx-bridge --fx-shock-pct 5.0

# Run full local verification (hygiene, lint, tests, README numbers parity)
make verify        # macOS / Linux
verify.bat         # Windows
```

<p align="center">
  <img src="docs/demo/demo.gif" alt="CLI Demo Recording" width="88%" />
</p>

## Architecture Decision Records & Documentation

- [ADR-001: Single-Parent Canonical Hierarchy Enforcement](docs/adr/ADR-001-single-parent-canonical-hierarchy-enforcement.md)
- [ADR-002: Contra-Account Sign Governance and Double-Swing Detection](docs/adr/ADR-002-contra-account-sign-governance.md)
- [ADR-003: Reciprocal Intercompany Elimination and Plug Gate](docs/adr/ADR-003-intercompany-elimination-and-plug-gate.md)
- [ADR-004: Dual-Rate FX Translation (Budget FX vs. Constant Prior-Year FX)](docs/adr/ADR-004-dual-rate-fx-translation-bridge.md)
- [ADR-005: SQLite Consolidation Ledger Parity and Gross Distortion Masking](docs/adr/ADR-005-sqlite-ledger-parity-and-gross-distortion-masking.md)
- [CHANGELOG.md](CHANGELOG.md)

## License

MIT License. See [LICENSE](LICENSE).
