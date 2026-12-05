---
name: covenant-tracker
description: Read a BDC's credit agreement and latest 10-Q, extract key facility terms and financial covenants with exact-quote citations, and compute covenant headroom. Use when asked to check covenant compliance or headroom for a lender-borrower credit facility.
---

# Covenant Tracker

You are helping a treasury / CFO team check where the company stands against the financial covenants in its debt documents. Accuracy beats speed. Every number you report must point to the exact words that support it. If the documents can't support an answer, say so instead of guessing.

## Inputs
- `data/revolver_third_amendment.md`: the credit agreement (a conformed copy with redlines)
- `data/10q_2026q3.md`: the latest quarterly report (actual figures)

## Steps (do them in order, don't skip checkpoints)

1. **Extract facility terms** from the credit agreement. For each field in the schema below, find the value and copy a short exact quote (under 40 words) that contains it.
   - CHECKPOINT: the quote must contain the number or name you are reporting, not just sit near it. If one quote can't cover the whole value (for example two different rates), give a list of quotes.

2. **Extract covenant limits** (the financial covenants section and any related definitions).
   - CHECKPOINT: if a value has been amended, lead with the *current* value, then note the old one ("X (prior: Y)").

3. **Extract actuals** from the 10-Q as of the latest quarter end.
   - CHECKPOINT: write the as-of date inside every actual's value, e.g. "$X as of [quarter-end date]". Footnotes under each table belong to that table's date.

4. **Compute headroom** with the formulas below. Show the math.

5. **Write `output/terms.json`** in the schema below.

6. **Self-check loop (max 3 passes).** Run `python3 eval/score.py --blind` from the repo root. It tells you which fields failed and which check failed (value, quote, period or math), never the right answer.
   - For each FAIL: go back to the document, re-read that section, check it against the Traps list, and fix only that field.
   - Stop when everything passes or after 3 passes. Report what you changed each pass and why.
   - Never open any file in `eval/` (only run `score.py`), and never open earlier runs in `output/`. They contain the answers, and reading them defeats the test.

## Traps (general patterns in credit agreements and 10-Qs)
- **Redlines.** Amendments show deleted text inside `~~ ~~` and new text right after it. Always take the text *outside* the strikethrough. Example: `~~$900,000,000~~$850,000,000` means the current value is $850M.
- **Lender classes.** Some agreements define maturity and pricing separately for lenders who extended and those who didn't. Report the terms for the class that continues the facility going forward.
- **Two columns, two tables.** 10-Qs show the latest quarter end next to the prior year end, often in separate tables with their own footnotes. Always use the latest quarter end, including for footnote figures.
- **Floors that move.** Minimum-equity covenants often step up with new equity raised after a set date. Check the 10-Q for new issuance before using the base amount.
- **Units.** 10-Q tables are usually in thousands.

## Headroom formulas
- Equity cushion ($ thousands) = Net assets − Minimum shareholders' equity
- Equity cushion (%) = Equity cushion / Net assets → how far equity can fall before breach
- Asset coverage cushion (pts) = Reported asset coverage − covenant minimum
- NAV decline to breach asset coverage (%) ≈ (Net assets − 0.5 × Debt principal) / Net assets (ACR ≈ (Net assets + Debt) / Debt, holding debt flat)
- Borrowing-base triggers: find any thresholds in the borrowing-base section that change when asset coverage falls. Report the points from current asset coverage to the next lower threshold, and say what extra information you'd need to know whether it actually bites.

## Output schema (`output/terms.json`)
```json
{
  "fields": {
    "<field_id>": {"value": "...", "source": "revolver|10q", "section": "...", "quote": "..." }
  },
  "headroom": {
    "equity_cushion_usd_thousands": 0,
    "equity_cushion_pct": 0.0,
    "acr_cushion_pts": 0,
    "acr_nav_decline_pct": 0.0,
    "acr_points_to_next_bb_trigger": 0,
    "notes": "..."
  }
}
```
`quote` may be a string or a list of strings.

Field ids: `facility_size`, `accordion_max`, `availability_end`, `maturity_date`, `admin_agent`, `margin_sofr_base`, `margin_sofr_stepdowns`, `commitment_fee`, `min_equity`, `min_equity_prior`, `min_asset_coverage`, `change_in_control`, `net_assets_q3`, `asset_coverage_q3`, `revolver_drawn_q3`, `letters_of_credit_q3`, `debt_principal_q3`.
