-- SQLite Consolidation Ledger Schema for AOP Hierarchy Guard
CREATE TABLE IF NOT EXISTS aop_translated_lines (
    line_id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_code TEXT NOT NULL,
    region TEXT NOT NULL,
    account_code TEXT NOT NULL,
    parent_section TEXT NOT NULL,
    currency TEXT NOT NULL,
    local_amount REAL NOT NULL,
    budget_fx_rate REAL NOT NULL,
    constant_py_fx_rate REAL NOT NULL,
    budget_usd REAL NOT NULL,
    constant_py_usd REAL NOT NULL,
    fx_translation_impact_usd REAL NOT NULL,
    ebitda_sign INTEGER NOT NULL,
    is_intercompany INTEGER NOT NULL,
    is_eliminated INTEGER NOT NULL
);

CREATE VIEW IF NOT EXISTS vw_consolidated_pnl AS
SELECT
    parent_section,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN budget_usd ELSE 0.0 END), 2) AS net_budget_usd,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN constant_py_usd ELSE 0.0 END), 2) AS net_constant_py_usd,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN fx_translation_impact_usd ELSE 0.0 END), 2) AS net_fx_impact_usd,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN budget_usd * ebitda_sign ELSE 0.0 END), 2) AS ebitda_contribution_usd
FROM aop_translated_lines
GROUP BY parent_section
ORDER BY parent_section;

CREATE VIEW IF NOT EXISTS vw_entity_fx_bridge AS
SELECT
    entity_code,
    region,
    currency,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN budget_usd * ebitda_sign ELSE 0.0 END), 2) AS budget_ebitda_usd,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN constant_py_usd * ebitda_sign ELSE 0.0 END), 2) AS constant_py_ebitda_usd,
    ROUND(SUM(CASE WHEN is_eliminated = 0 THEN fx_translation_impact_usd * ebitda_sign ELSE 0.0 END), 2) AS fx_ebitda_impact_usd
FROM aop_translated_lines
GROUP BY entity_code, region, currency
ORDER BY entity_code;

CREATE VIEW IF NOT EXISTS vw_ic_elimination_audit AS
SELECT
    account_code,
    COUNT(*) AS line_count,
    ROUND(SUM(budget_usd), 2) AS gross_ic_usd,
    ROUND(SUM(CASE WHEN is_eliminated = 1 THEN budget_usd ELSE 0.0 END), 2) AS eliminated_ic_usd
FROM aop_translated_lines
WHERE is_intercompany = 1
GROUP BY account_code
ORDER BY account_code;
