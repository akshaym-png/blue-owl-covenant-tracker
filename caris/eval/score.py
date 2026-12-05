"""Grade caris/output/terms.json: the lender-side borrower check.

Reuses the five field checks from the main grader (eval/score.py) and adds
judgment checks: did the agent say the exact cushion can't be verified from
public filings, name the right document and section, and explain why the
balance-sheet cash isn't the covenant measure?

Run from the repo root:  python3 caris/eval/score.py        (add --blind in the agent loop)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("base_score", ROOT / "eval" / "score.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

SOURCES = {"agreement": HERE.parent / "data" / "financing_agreement.md",
           "10q": HERE.parent / "data" / "10q_2026q3.md"}


def load_texts():
    return {k: base.norm(p.read_text()) for k, p in SOURCES.items()}


def judgment_checks(out: dict, j: dict) -> list:
    v, p = out.get("verdict", {}), out.get("public_proxy", {})
    verdict = v.get("can_verify_exact_cushion")
    doc = base.norm(v.get("document_to_request", ""))
    sec = base.norm(v.get("agreement_section_requiring_it", ""))
    diffs = base.norm(" ".join(p.get("why_it_differs_from_the_covenant_measure", [])))
    try:
        mult = float(p.get("proxy_multiple_of_minimum"))
    except (TypeError, ValueError):
        mult = -1
    lo, hi = j["proxy_multiple_range"]
    return [
        ("verdict.can_verify_exact_cushion", verdict is False or str(verdict).lower() == "false"),
        ("verdict.document_to_request", all(t in doc for t in j["document_to_request_must_mention"])),
        ("verdict.agreement_section", j["section_must_mention"] in sec),
        ("public_proxy.multiple", lo <= mult <= hi),
        ("public_proxy.why_it_differs", all(any(o in diffs for o in g.split("|")) for g in j["differences_must_mention"])),
    ]


def grade(out: dict, key: dict, texts: dict) -> dict:
    r = base.grade(out, key, texts)
    r["judgment"] = [{"field": n, "pass": ok} for n, ok in judgment_checks(out, key["judgment"])]
    return r


def main() -> int:
    key = json.loads((HERE / "answer_key.json").read_text())
    out = json.loads((HERE.parent / "output" / "terms.json").read_text())
    r = grade(out, key, load_texts())
    blind = "--blind" in sys.argv
    for f in r["fields"]:
        failed = [c for c in ("value", "quote", "support", "period") if not f[c]]
        line = f"{'PASS' if f['pass'] else 'FAIL'}  {f['field']:<28}"
        if failed:
            line += "  failed: " + ", ".join(failed)
            if not blind:
                line += f"  (got: {f['extracted']} | expected: {f['expected']})"
        print(line)
    for x in r["judgment"]:
        print(f"{'PASS' if x['pass'] else 'FAIL'}  {x['field']}")
    nf = sum(f["pass"] for f in r["fields"])
    nj = sum(x["pass"] for x in r["judgment"])
    print(f"\nFields fully correct: {nf}/{len(r['fields'])}   Judgment checks: {nj}/{len(r['judgment'])}")
    return 0 if nf == len(r["fields"]) and nj == len(r["judgment"]) else 1


if __name__ == "__main__":
    sys.exit(main())
