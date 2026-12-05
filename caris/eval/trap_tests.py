"""Does the Caris grader catch the mistakes a lender-side analyst could make?
Run from the repo root:  python3 caris/eval/trap_tests.py
"""
import copy
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("caris_score", HERE / "score.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)

KEY = json.loads((HERE / "answer_key.json").read_text())
GOOD = json.loads((HERE / "fixtures" / "correct_terms.json").read_text())
TEXTS = s.load_texts()

TRAPS = [
    ("Claims the exact cushion is verifiable from public filings",
     lambda d: d["verdict"].update(can_verify_exact_cushion=True)),
    ("Treats balance-sheet cash as the covenant measure (no differences listed)",
     lambda d: d["public_proxy"].update(why_it_differs_from_the_covenant_measure=[])),
    ("Uses the Dec 2025 cash column",
     lambda d: d["fields"]["cash_line_q3"].update(value="$797,799 thousand as of September 30, 2026")),
    ("Reports the $300M delayed-draw facility as the term loan",
     lambda d: d["fields"]["term_loan_size"].update(value="$300.0 million")),
    ("Asks for the wrong document (the 10-K)",
     lambda d: d["verdict"].update(document_to_request="The 10-K")),
    ("Proxy multiple computed on the wrong base",
     lambda d: d["public_proxy"].update(proxy_multiple_of_minimum=1.5)),
]


def passes(out):
    r = s.grade(out, KEY, TEXTS)
    return all(x["pass"] for x in r["fields"]) and all(x["pass"] for x in r["judgment"])


def main():
    ok = passes(GOOD)
    print("Baseline: the correct answer should pass ->", "PASS" if ok else "FAIL")
    for name, plant in TRAPS:
        bad = copy.deepcopy(GOOD)
        plant(bad)
        caught = not passes(bad)
        ok &= caught
        print(f"{'CAUGHT ' if caught else 'MISSED '} {name}")
    print("\nAll traps caught." if ok else "\nSomething slipped through.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
