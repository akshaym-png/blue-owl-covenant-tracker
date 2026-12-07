# Week 1 at Blue Owl Capital Corp: a covenant tracker

**Live page:** https://blue-owl-covenant-tracker.vercel.app/

A hypothetical Hebbia deployment, built only from public SEC filings. I wanted to show what I'd do in the first week as an AI Strategist: pick one high-value workflow, prove the answers are right, then lay out where to expand.

An independent case study using public filings only. Not investment advice.

## The finding

Blue Owl's tightest covenant on its $4B Truist revolver is the **minimum equity floor**, not the 150% asset coverage test BDCs are best known for. Net assets could fall about **29%** before that test breaks, versus about **41%** for asset coverage, if debt stays flat. The June 2026 amendment also **lowered the floor from $5.10B to $4.98B**. (Net assets fell $382M over 2026 so far, but that includes distributions and buybacks, so the filings don't show the cut was a response to losses.)

**What I'd tell treasury:** at 184%, Blue Owl is already in the 175–200% tier of the borrowing-base rules (§5.13), where concentration limits are tighter than above 200%. The next tier is 9 points away at 175%. Check the latest borrowing-base certificate (not public) to see whether those limits are cutting borrowing capacity.

| Covenant | Limit | Q3 2026 | Headroom |
|---|---|---|---|
| Min. shareholders' equity (§6.07(a)) | $4.98B | $7.01B | $2.03B (NAV can fall ~29%) |
| Asset coverage (§6.07(b)) | ≥ 150% | 184% | 34 pts (NAV can fall ~41%) |
| Revolver availability | $4.00B | $920.5M drawn | $3.04B (after $37.4M of letters of credit) |

## What's in here

```
skill/SKILL.md        the agent: a Claude Code skill with step-by-step checkpoints and a self-check loop
data/                 the source filings as text (credit agreement amendment, Q3 2026 10-Q, and the June 2026 8-K for the old $4,025M facility size)
output/terms.json     17 extracted fields from a fresh Claude Code run, each with the quote(s) it came from
output/reference_run.json   my own reference extraction, made in the same session as the answer key (not a fresh run)
output/run1_fresh_terms.json   the first fresh run (16 fields, graded with the original grader, before the upgrade)
eval/answer_key.json  answers I checked by hand against the filings
eval/score.py         grader: value, current-vs-stale, quote exists, quote supports value, period, headroom math
eval/trap_tests.py    9 planted mistakes the grader must catch, plus a check that the page shows the graded numbers
eval/render_page.py   writes the page's quote table from output/terms.json, so the page shows exactly what was graded
CLEANROOM.md          steps for a sealed re-run: a folder with no grader or key, session log exported, graded afterward
public/index.html     the live page (deployed on Vercel)
```

## Run it yourself (free)

```bash
git clone https://github.com/akshaym-png/blue-owl-covenant-tracker
cd blue-owl-covenant-tracker
claude          # open Claude Code, then ask: "run the covenant-tracker skill in skill/SKILL.md"
python3 eval/score.py
python3 eval/render_page.py   # rebuild the page's quote table from output/terms.json
python3 eval/trap_tests.py
```

The skill has a built-in loop. The agent runs `python3 eval/score.py --blind`, which says which fields failed and which check failed (never the right answer), goes back to the document for those fields, and retries up to 3 times.

## How I know it's right (and what that doesn't prove)

- **Fresh run: <!--BADGE2-->17/17 fields fully correct, 5/5 headroom numbers<!--/BADGE2-->** against my hand-checked answer key. The session was told to use only the skill and the two filings and not to open `eval/`, and a clean-room re-run, done in a separate folder with no grader, no answer key and no self-check loop, scored 17/17 fields and 5/5 headroom math (Blue Owl) and 10/10 fields and 5/5 judgment checks (Caris). Session logs: [output/cleanroom/](https://github.com/akshaym-png/blue-owl-covenant-tracker/tree/master/output/cleanroom) and [caris/output/cleanroom/](https://github.com/akshaym-png/blue-owl-covenant-tracker/tree/master/caris/output/cleanroom). Steps in [CLEANROOM.md](CLEANROOM.md).
- **Five checks per field, no AI in the grader:** the value matches, the current value comes before any stale one, the quote exists word for word, the quote actually contains the value, and quarter-end figures state their date. Then it recomputes the headroom math.
- **9 for 9 on planted mistakes:** old maturity, old equity floor, Dec 2025 column, stale cover-page size, invented quote, old and new terms swapped, a real quote that doesn't support the value, deleted headroom math, and the $42.2M letters-of-credit figure from the wrong footnote. That last one is a mistake I made on the first version of the page. A reviewer caught it, and now it's a test, along with a check that the page shows the graded numbers.
- **What it doesn't prove:** that the skill works on a new agreement. I wrote its trap list after studying this one, and in production nobody has tomorrow's answer key. On a new filing, only the quote, support, period and math checks can run, and a person reviews anything that drives a decision.

## What makes these documents hard

1. **Redlines.** The amendment shows deleted text next to new text (`~~$5,100,000,000~~$4,980,000,000`). A careless read takes the old number.
2. **Two lender classes.** Maturity and pricing are defined separately for extending and non-extending lenders.
3. **Two columns.** The 10-Q shows Sep 2026 beside Dec 2025, and grabbing the wrong one misstates net assets by $382M.
4. **Footnotes follow their table's date.** The Sep 2026 debt table says $37.4M of letters of credit. The Dec 2025 table right below it says $42.2M. I grabbed the wrong one the first time.
5. **Moving floors.** The equity floor rises by 25% of new stock sales, so you have to check issuance first. (Blue Owl sold no new shares in Q3, since DRIP shares were bought in the open market, so it stays at $4.98B.)

## The 90-day plan

| Phase | Team | Use case |
|---|---|---|
| Days 1–30 (land) | CFO / Treasury | This tracker, across all 19 debt instruments |
| Days 31–60 | Portfolio management | A *different* workflow: Blue Owl as lender, checking 233 borrowers' covenants from their agreements and compliance certificates. Pilot on one borrower first. |
| Days 61–90 | Underwriting | IC memo and precedent-terms library |
| Next | Origination | Refinancing-signal watch |

### Worked example of days 31–60: Caris Life Sciences (`caris/`)

Caris's April 2026 financing agreement names Blue Owl Capital Corporation as administrative agent. Here Blue Owl is the lender, so this is a separate lender-side skill, not the treasury one reused.

**The analyst's question:** "Can I verify Caris's quarter-end covenant headroom from public filings? If not, what do I request?"

**The agent's first answer (fresh session, 10/10 fields, 5/5 judgment checks):** No, not exactly. The covenant is Qualified Cash ≥ $50M (§6.8). Caris *states* it complied at Sep 30, 2026, and public cash plus securities are about $767M (~15x). But Qualified Cash counts only unrestricted cash of the borrower and guarantors, held in accounts under control agreements. Those accounts aren't disclosed, the §5.13 deadline is redacted, and payroll and tax accounts are excluded. Request the Q3 compliance certificate's Qualified Cash report (§5.1(d)).

```bash
python3 caris/eval/score.py        # grade the run
python3 caris/eval/trap_tests.py   # 6 planted mistakes, all caught
```

**Potential capacity at full adoption (not measured ROI):** about 2,150 analyst hours a year (≈ $323K at $150/hr). Hours per review, % saved, the hourly rate and the 150 deals screened a year are my estimates. Only the 19 instruments and 233 portfolio companies come from the 10-Q. The treasury pilot is only about $23K of that. Real ROI would need measured time saved including human review, actual usage, and license cost.

## Sources
- [Third Amendment to Revolving Credit Agreement, Exhibit 10.1 (June 25, 2026)](https://www.sec.gov/Archives/edgar/data/1655888/000119312526290670/d58696dex101.htm)
- [8-K announcing the amendment (June 30, 2026)](https://www.sec.gov/Archives/edgar/data/1655888/000119312526290670/d58696d8k.htm) (saved as `data/8k_2026-06-30.md`)
- [Q3 2026 10-Q (Nov 4, 2026)](https://www.sec.gov/Archives/edgar/data/1655888/000165588826000069/obdc-20260930.htm)

Built by Akshay Mehta · total cost $0 (Claude Code on a Pro plan, GitHub, Vercel free tier)
