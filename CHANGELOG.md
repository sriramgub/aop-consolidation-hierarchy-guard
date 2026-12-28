# Changelog

All notable changes to `aop-consolidation-hierarchy-guard` are documented in this file.

## [1.0.0] - 2026-12-28

### Added
- Five Architectural Decision Records (`ADR-001` through `ADR-005`) covering single-parent hierarchy enforcement, contra-account sign governance, intercompany elimination plug gates, dual-rate FX translation bridges, and SQLite ledger parity.
- Complete executive `README.md` anchored to `docs/metrics.json` with machine-checked metric parity.

## [0.3.0] - 2026-12-28

### Added
- Hardened zero-dependency GitHub Actions CI workflow (`.github/workflows/ci.yml`) testing Python 3.11 through 3.13 across `main`/`master` with quote-safe heredoc step summaries and CLI exit-code checks.
- Sage Silk visual suite: `docs/banner.svg`, `docs/architecture.svg`, `assets/social-preview.png`, and three Matplotlib charts under `docs/charts/`.
- Recorded CLI demo artifacts (`docs/demo/demo.mp4`, `docs/demo/demo.gif`, `docs/demo/manifest.json`).
- Dual-published interactive GitHub Pages explorer (`/` and `docs/`) with live non-USD FX shock simulator and Sage Silk / Deep Moss Dark theme toggle.

## [0.2.0] - 2026-12-28

### Added
- Unit and property test suite (`97` tests, `99.43%` line coverage) spanning FX shock curves, fault algebraic conservation, configuration guards, SQLite views, and CLI exit codes.
- Four deterministic experiments (`exp01` through `exp04`) writing JSON receipts under `experiments/results/`.
- Zero-dependency AST and 100-character line-length lint checker (`tools/check_lint.py`).

## [0.1.0] - 2026-12-28

### Added
- Core Python 3.11+ package `aop_guard` (`config`, `models`, `sql_store`, `engine`, `errors`, `cli`, `__main__`).
- SQLite multi-entity consolidation schema and 3 analytical views (`sql/aop_consolidation_schema.sql`).
- Four-entity (`US-CORP`, `UK-EMEA`, `IN-APAC`, `SG-APAC`), 12-account, 38-line FY2026 AOP fixture (`data/aop_submissions.json`, `data/hierarchy.json`, `config/policy.json`).
