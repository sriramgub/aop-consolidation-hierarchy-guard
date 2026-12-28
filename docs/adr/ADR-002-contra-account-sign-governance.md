# ADR-002: Contra-Account Sign Governance and Double-Swing Detection

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Sriram Gubbala

## Context

Regional finance teams often submit contra-revenue accounts (such as client volume rebates `REV_CONTRA_REBATES`) as positive magnitudes instead of negative credits. A sign flip on a contra-revenue line does not create a `1x` error; it creates a `2x` EBITDA distortion because the amount is added to revenue instead of subtracted.

## Decision

Tag every contra account with `is_contra: true` and `expected_sign: -1` in `data/hierarchy.json`. Flag a `CONTRA_SIGN_FLIP` fault whenever a contra-revenue line arrives with a positive local amount, quantify the exact `2x` EBITDA impact (`$793,600.00` on `UK-EMEA`'s `GBP 310,000.00` rebate line), and normalize the canonical balance to `-abs(local_amount)` inside the consolidated ledger.

## Consequences

- **Positive:** Prevents silent revenue overstatements from masking true gross margin compression in regional P&L reviews.
- **Trade-off:** Requires every contra account in the chart of accounts to carry an explicit `is_contra` metadata flag.
