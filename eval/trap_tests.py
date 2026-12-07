"""Does the grader catch realistic mistakes? And does the live page match the graded numbers?

Each test takes a known-correct extraction (eval/fixtures/correct_terms.json),
plants one mistake, and checks that the grader fails it.
Run from the repo root:  python3 eval/trap_tests.py
"""
import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402
import render_page  # noqa: E402

ROOT = score.ROOT
KEY = json.loads((ROOT / "eval" / "answer_key.json").read_text())
GOOD = json.loads((ROOT / "eval" / "fixtures" / "correct_terms.json").read_text())
TEXTS = score.load_texts()


def set_field(d, name, **kw):
    d["fields"][name].update(kw)


TRAPS = [
    ("Old maturity date from the struck redline",
     lambda d: set_field(d, "maturity_date", value="November 22, 2029")),
    ("Old equity floor ($5.10B) from the struck redline",
     lambda d: set_field(d, "min_equity", value="$5,100,000,000 plus 25% of new equity")),
    ("Net assets from the Dec 2025 column",
     lambda d: set_field(d, "net_assets_q3", value="$7,397,279 thousand as of September 30, 2026")),
    ("Stale facility size from the cover page",
     lambda d: set_field(d, "facility_size", value="$2,985,000,000")),
    ("Invented quote",
     lambda d: set_field(d, "admin_agent", quote="Truist Bank is the lead lender and agent")),
    ("Old and new maturity swapped (old labelled current)",
     lambda d: set_field(d, "maturity_date", value="November 22, 2029 (current); prior: June 25, 2031")),
    ("Real quote that doesn't support the value",
     lambda d: set_field(d, "asset_coverage_q3", source="revolver", quote="TRUIST BANK, as Administrative Agent")),
    ("Headroom calculation deleted",
     lambda d: d.update(headroom={})),
    ("Letters of credit from the Dec 2025 footnote ($42.2M, the error I made on the page)",
     lambda d: set_field(d, "letters_of_credit_q3", value="$42.2 million as of September 30, 2026",
                         quote="reduced by $42.2 million of outstanding letters of credit")),
]


def passes(out) -> bool:
    r = score.grade(out, KEY, TEXTS)
    return all(x["pass"] for x in r["fields"]) and all(m["pass"] for m in r["math"])


def page_check():
    """The page is hand-written HTML, separate from the graded JSON, so check it too."""
    page = (ROOT / "public" / "index.html").read_text()
    # headline numbers must be on the page; the wrong-footnote figure must not be in the availability row
    must = ["after $37.4M of letters of credit", "$4.98B", "$2.03B", "184%", "$920.5M", "$3.04B"]
    banned = ["~$42M", "after $42", "$42.2M of letters"]
    missing = [m for m in must if m not in page]
    found = [b for b in banned if b in page]
    # the quote table must be exactly what render_page.py builds from the graded run
    run = json.loads((ROOT / "output" / "terms.json").read_text())
    if render_page.block(page) != render_page.render(run):
        missing.append("quote table out of date with output/terms.json (run eval/render_page.py)")
    return missing, found


def main() -> int:
    ok = True
    print("Baseline: the correct extraction should pass ->", "PASS" if passes(GOOD) else "FAIL")
    ok &= passes(GOOD)
    for name, plant in TRAPS:
        bad = copy.deepcopy(GOOD)
        plant(bad)
        caught = not passes(bad)
        ok &= caught
        print(f"{'CAUGHT ' if caught else 'MISSED '} {name}")
    missing, found = page_check()
    page_ok = not missing and not found
    ok &= page_ok
    print(f"{'PASS   ' if page_ok else 'FAIL   '} Live page shows the graded numbers"
          + (f" (missing: {missing})" if missing else "") + (f" (stale: {found})" if found else ""))
    print("\nAll traps caught and page consistent." if ok else "\nSomething slipped through.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
