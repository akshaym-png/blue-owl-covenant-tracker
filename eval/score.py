"""Grade output/terms.json against the hand-checked answer key.

Two checks per field, both deterministic (no AI involved, costs nothing):
  1. Value  - does the extracted value match the answer key?
  2. Quote  - does the cited quote appear word for word in the source document?

Run from the repo root:  python eval/score.py
Agent loop mode:         python eval/score.py --blind
  (prints only pass/fail per field, never the expected answer, so the agent
   has to go back to the document instead of copying the key)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "revolver": ROOT / "data" / "revolver_third_amendment.md",
    "10q": ROOT / "data" / "10q_2026q3.md",
}


def norm(text: str) -> str:
    """Lowercase and strip spaces, $, commas, % and markdown so formats compare fairly."""
    text = text.lower().replace("’", "'")
    return re.sub(r"[\s$,%*|_]", "", text)


def value_ok(value: str, key: dict) -> bool:
    v = norm(value)
    if "accept" in key:
        return any(a in v for a in key["accept"])
    # accept_all_of: every item must appear; "a|b" means either a or b
    return all(any(opt in v for opt in item.split("|")) for item in key["accept_all_of"])


def quote_ok(quote: str, source_text: str) -> bool:
    return bool(quote) and norm(quote) in source_text


def main() -> int:
    key = json.loads((ROOT / "eval" / "answer_key.json").read_text())
    key.pop("_note", None)
    out = json.loads((ROOT / "output" / "terms.json").read_text())["fields"]
    texts = {name: norm(path.read_text()) for name, path in SOURCES.items()}

    rows, v_pass, q_pass = [], 0, 0
    for field, k in key.items():
        got = out.get(field, {})
        v = value_ok(str(got.get("value", "")), k)
        q = quote_ok(got.get("quote", ""), texts.get(got.get("source", ""), ""))
        v_pass += v
        q_pass += q
        rows.append({"field": field, "value_correct": v, "quote_verified": q,
                     "extracted": got.get("value", "MISSING"), "expected": k["answer"]})

    total = len(key)
    blind = "--blind" in sys.argv
    for r in rows:
        mark = "PASS" if r["value_correct"] and r["quote_verified"] else "FAIL"
        print(f"{mark}  {r['field']:<22} value={'ok' if r['value_correct'] else 'WRONG':<5} "
              f"quote={'found' if r['quote_verified'] else 'NOT FOUND'}")
    print(f"\nValues correct: {v_pass}/{total}   Quotes verified in source: {q_pass}/{total}")

    if blind:
        return 0 if v_pass == total and q_pass == total else 1
    (ROOT / "eval" / "results.json").write_text(json.dumps(
        {"values_correct": v_pass, "quotes_verified": q_pass, "total": total, "rows": rows}, indent=2))
    return 0 if v_pass == total and q_pass == total else 1


if __name__ == "__main__":
    sys.exit(main())
