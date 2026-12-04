# Week 1 at Blue Owl Capital Corp: a covenant tracker

**Live page:** https://blue-owl-covenant-tracker.vercel.app/

A hypothetical Hebbia deployment, built only from public SEC filings. I wanted to show what I'd do in the first week as an AI Strategist: pick one high-value workflow, prove the answers are right, then lay out where to expand.

Blue Owl isn't a named Hebbia customer as far as I know. Nothing here is investment advice.

## The finding

Blue Owl's tightest covenant on its $4B Truist revolver is the **minimum equity floor**, not the 150% asset coverage test BDCs are best known for. Net assets could fall about **29%** before that test breaks, versus about **41%** for asset coverage. The lenders also **lowered the floor from $5.10B to $4.98B** in the June 2026 amendment, the same year net assets dropped from $7.40B to $7.01B.

| Covenant | Limit | Q3 2026 | Headroom |
|---|---|---|---|
| Min. shareholders' equity (§6.07(a)) | $4.98B | $7.01B | $2.03B (NAV can fall ~29%) |
| Asset coverage (§6.07(b)) | ≥ 150% | 184% | 34 pts (NAV can fall ~41%) |
| Revolver availability | $4.00B | $920.5M drawn | $3.04B |

## What's in here

```
skill/SKILL.md        the agent: a Claude Code skill with step-by-step checkpoints and a self-check loop
data/                 the two source filings as text (credit agreement amendment + Q3 2026 10-Q)
output/terms.json     16 extracted fields, each with the exact quote it came from
eval/answer_key.json  answers I checked by hand against the filings
eval/score.py         grader: checks every value and confirms every quote exists word for word
public/index.html     the live page (deployed on Vercel)
```

## Run it yourself (free)

```bash
git clone https://github.com/akshaym-png/blue-owl-covenant-tracker
cd blue-owl-covenant-tracker
claude          # open Claude Code, then ask: "run the covenant-tracker skill in skill/SKILL.md"
python3 eval/score.py
```

The skill has a built-in loop. The agent runs `python3 eval/score.py --blind`, which only says which fields failed (never the right answer), goes back to the document for those fields, and retries up to 3 times.

## How I know it's right

- **16/16 values correct, 16/16 quotes found word for word in the source.** The grader is plain Python, with no AI grading AI.
- **The grader catches real mistakes.** I planted five: the old maturity date, the old equity floor, the Dec 2025 column, the stale facility size on the cover page, and a made-up quote. It flagged all five.
- **It caught my own bug too.** The first version marked correct dates as wrong because of how it handled commas. Fixed.
- **Fresh-session check:** a new Claude Code session that only saw the skill file and the two filings scored 16/16 on its first pass without opening the answer key. Caveat: I wrote the skill's Traps section after studying this agreement, and one example in it gives away the equity-floor answer, so the real test is a document the skill hasn't seen. That's next.

## What makes these documents hard

1. **Redlines.** The amendment shows deleted text next to new text (`~~$5,100,000,000~~$4,980,000,000`). A careless read takes the old number.
2. **Two lender classes.** Maturity and pricing are defined separately for extending and non-extending lenders.
3. **Two columns.** The 10-Q shows Sep 2026 beside Dec 2025, and grabbing the wrong one misstates net assets by $382M.
4. **Moving floors.** The equity floor rises by 25% of new stock sales, so you have to check issuance first. (Q3 only had DRIP shares, which don't count, so it stays at $4.98B.)

## The 90-day plan

| Phase | Team | Use case |
|---|---|---|
| Days 1–30 (land) | CFO / Treasury | This tracker, across all 19 debt instruments |
| Days 31–60 | Portfolio management | Same skill on borrower compliance packages for 233 portfolio companies |
| Days 61–90 | Underwriting | IC memo and precedent-terms library |
| Next | Origination | Refinancing-signal watch |

**ROI, assumptions labeled:** about 2,150 analyst hours a year (≈ $323K at $150/hr) once all three phases are live. Hours per review, % saved and the hourly rate are my estimates. The counts come from the 10-Q. The land phase on its own is small (about 152 hrs). The value comes from expanding, which is why the plan is sequenced this way.

## Sources
- [Third Amendment to Revolving Credit Agreement, Exhibit 10.1 (June 25, 2026)](https://www.sec.gov/Archives/edgar/data/1655888/000119312526290670/d58696dex101.htm)
- [8-K announcing the amendment (June 30, 2026)](https://www.sec.gov/Archives/edgar/data/1655888/000119312526290670/d58696d8k.htm)
- [Q3 2026 10-Q (Nov 4, 2026)](https://www.sec.gov/Archives/edgar/data/1655888/000165588826000069/obdc-20260930.htm)

Built by Akshay Mehta · total cost $0 (Claude Code on a Pro plan, GitHub, Vercel free tier)
