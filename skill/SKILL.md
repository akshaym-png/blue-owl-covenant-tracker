---
name: covenant-tracker
description: Read a BDC's credit agreement and latest 10-Q, extract key facility terms and financial covenants with exact-quote citations, and compute covenant headroom. Use when asked to check covenant compliance or headroom for a lender-borrower credit facility.
---

# Covenant Tracker

You are helping a treasury / CFO team check where the company stands against the financial covenants in its debt documents. Accuracy beats speed. Every number you report must point to the exact words it came from.

## Inputs
- `data/revolver_third_amendment.md`: the credit agreement (a conformed copy with redlines)
- `data/10q_2026q3.md`: the latest quarterly report (actual figures)

## Steps (do them in order, don't skip checkpoints)

1. **Extract facility terms** from the credit agreement. For each field in the schema below, find the value and copy a short exact quote (under 40 words) that contains it.
   - CHECKPOINT: open the quote and confirm the value is in it, word for word.

2. **Extract covenant limits** (Section 6.07 and any related definitions).
   - CHECKPOINT: if a value has been amended, report the *current* value and note the old one.

3. **Extract actuals** from the 10-Q as of the latest quarter end (not the prior year-end column).
   - CHECKPOINT: confirm the column date.

4. **Compute headroom** with the formulas below. Show the math.

5. **Write `output/terms.json`** in the schema below.

6. **Self-check loop (max 3 passes).** Run `python eval/score.py --blind`. It only tells you which fields failed, never the right answer.
   - For each FAIL: go back to the document, re-read that section, check it against the Traps list, and fix only that field.
   - Stop when everything passes or after 3 passes. Report what you changed each pass and why.
   - Never open `eval/answer_key.json`. Reading the key defeats the test.

## Traps in this document (learned the hard way)
- **Redlines.** The amendment shows deleted text inside `~~ ~~` and new text right after it. Always take the text *outside* the strikethrough. Example: `~~$900,000,000~~$850,000,000` means the current value is $850M.
- **Lender classes.** Some agreements define maturity and pricing separately for lenders who extended and those who didn't. Report the terms for the class that continues the facility going forward.
- **Two columns.** 10-Q balance sheets show the latest quarter end next to the prior year end. Always use the latest quarter end.
- **The equity floor can move.** It goes up by 25% of net cash proceeds from new share sales after the Third Amendment (DRIP excluded). Check the 10-Q for new issuance before using the base amount in the minimum-equity covenant.
- **Units.** 10-Q tables are in thousands.

## Headroom formulas
- Equity cushion ($) = Net assets − Minimum shareholders' equity
- Equity cushion (%) = Equity cushion / Net assets → how far equity can fall before breach
- Asset coverage cushion (pts) = Reported asset coverage − 150%
- NAV decline to breach asset coverage ≈ Net assets − 0.5 × Debt principal (because ACR ≈ (Net assets + Debt) / Debt; holds debt flat)

## Output schema (`output/terms.json`)
```json
{
  "fields": {
    "<field_id>": {"value": "...", "source": "revolver|10q", "section": "...", "quote": "..."}
  },
  "headroom": { ... }
}
```
Field ids: `facility_size`, `accordion_max`, `availability_end`, `maturity_date`, `admin_agent`, `margin_sofr_base`, `margin_sofr_stepdowns`, `commitment_fee`, `min_equity`, `min_equity_prior`, `min_asset_coverage`, `change_in_control`, `net_assets_q3`, `asset_coverage_q3`, `revolver_drawn_q3`, `debt_principal_q3`.
