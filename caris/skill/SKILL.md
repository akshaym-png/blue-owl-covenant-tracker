---
name: borrower-covenant-check
description: Lender-side check for a portfolio analyst at a private credit fund. Read a borrower's credit agreement and latest 10-Q, find the financial covenants, say what the public filings can and can't verify, and name the exact document to request. Use when asked whether a borrower's covenant headroom can be verified.
---

# Borrower Covenant Check (lender side)

This is a different workflow from the treasury covenant tracker. There, the fund checked its *own* promises to its banks. Here, the fund is the **lender**, checking a **borrower's** promises to it. The documents, definitions and the decision are different.

**The analyst's question:** "Can I independently verify this borrower's quarter-end covenant headroom from what's public? If not, what exactly do I request?"

Your job is to answer that honestly. A reported "in compliance" is not the same as a verified cushion. If the filings can't support an exact number, say so and name the document that would.

## Inputs
- `data/financing_agreement.md`: the borrower's credit agreement (some terms redacted as `[***]`)
- `data/10q_2026q3.md`: the borrower's latest quarterly report

## Steps (in order, don't skip checkpoints)

1. **Facility basics.** Who is the administrative agent, the term loan size and the maturity. Every value needs an exact quote that contains it.
2. **Financial covenants.** Find each financial covenant: the threshold, when it's tested, and the *defined term* it's measured on.
   - CHECKPOINT: read the definition of the measured term in full. Covenants are measured on defined terms, which are often narrower than the similar-sounding line on the balance sheet.
3. **What the borrower reports.** Does the 10-Q state compliance? As of what date? Copy the sentence.
4. **What you can see.** Pull the closest public figures (balance sheet lines) as of the same quarter end, and state the date in each value.
   - CHECKPOINT: list every reason the public figure might differ from the defined term (whose accounts, restricted vs unrestricted, which accounts count, what's included).
5. **Verdict.** Can the exact cushion be verified from public filings? true/false. If false, name the document that would settle it and the section of the agreement that requires the borrower to deliver it.
6. **Write `output/terms.json`** (schema below), then self-check: run `python3 caris/eval/score.py --blind` from the repo root. It says which fields failed and which check failed, never the right answer. Fix only failed fields, max 3 passes. Never open any file in `caris/eval/` (only run the grader) or earlier runs in `caris/output/`.

## Traps
- **Defined term vs balance sheet.** A covenant on a defined cash measure is not tested on the "cash" line of the balance sheet.
- **Redactions.** `[***]` means the term was removed from the public copy. Don't guess what it says.
- **Two columns.** Use the latest quarter end, not the prior year end.
- **Units.** 10-Q tables are usually in thousands.
- **"In compliance" is the borrower's statement.** Report it as such, not as your verification.

## Output schema (`caris/output/terms.json`)
```json
{
  "fields": {
    "<field_id>": {"value": "...", "source": "agreement|10q", "section": "...", "quote": "... or [list]"}
  },
  "public_proxy": {
    "proxy_usd_thousands": 0,
    "proxy_multiple_of_minimum": 0.0,
    "what_it_includes": "...",
    "why_it_differs_from_the_covenant_measure": ["..."]
  },
  "verdict": {
    "can_verify_exact_cushion": false,
    "document_to_request": "...",
    "agreement_section_requiring_it": "...",
    "analyst_next_step": "..."
  }
}
```
Field ids: `admin_agent`, `term_loan_size`, `maturity_date`, `min_covenant_threshold`, `test_timing`, `covenant_measure_definition`, `reported_compliance_q3`, `cash_line_q3`, `st_securities_q3`, `reporting_requirement`.
