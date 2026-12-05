"""Grade output/terms.json against the hand-checked answer key.

Every check is deterministic Python (no AI, costs nothing). For each field:
  1. value   - the extracted value matches the key, and the current value comes
               before any stale one (old terms, wrong period)
  2. quote   - every cited quote appears word for word in the source document
  3. support - the quote(s) actually contain the number or name being reported
  4. period  - actual figures state the Sep 30, 2026 as-of date
Then the headroom math is recomputed and compared.

What this proves: the agent matched my answer key on this filing pair.
What it can't prove: accuracy on a new filing, where nobody has an answer key yet.
On a new filing only checks 2-4 and the math can run, plus human review.

Run from the repo root:  python3 eval/score.py
Agent loop mode:         python3 eval/score.py --blind
  (pass/fail and which check failed, never the expected answer)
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
PERIOD_MARKERS = ["september302026", "sep302026", "sept302026", "2026-09-30", "9/30/2026", "9/30/26"]


def norm(text: str) -> str:
    """Lowercase and strip spaces, $, commas, % and markdown so formats compare fairly."""
    text = str(text).lower().replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"[\s$,%*|_]", "", text)


def first_pos(text: str, options) -> int:
    hits = [text.find(o) for o in options if o in text]
    return min(hits) if hits else -1


def check_value(value: str, key: dict) -> bool:
    v = norm(value)
    if "accept" in key:
        pos = first_pos(v, key["accept"])
    else:
        groups = [g.split("|") for g in key["accept_all"]]
        if not all(first_pos(v, g) >= 0 for g in groups):
            return False
        pos = first_pos(v, groups[0])
    if pos < 0:
        return False
    stale = first_pos(v, key.get("reject", []))
    return stale < 0 or pos < stale  # the current value must lead


def quotes_of(field: dict):
    q = field.get("quote", "")
    return [q] if isinstance(q, str) else list(q)


def check_quote_found(field: dict, texts: dict) -> bool:
    src = texts.get(field.get("source", ""), "")
    qs = [q for q in quotes_of(field) if q]
    return bool(qs) and all(norm(q) in src for q in qs)


def check_support(field: dict, key: dict) -> bool:
    joined = norm(" ".join(quotes_of(field)))
    return all(first_pos(joined, g.split("|")) >= 0 for g in key.get("quote_must", []))


def check_period(field: dict, key: dict) -> bool:
    return not key.get("period") or first_pos(norm(field.get("value", "")), PERIOD_MARKERS) >= 0


def check_headroom(reported: dict, name: str, spec: dict) -> bool:
    try:
        got = float(reported[name])
    except (KeyError, TypeError, ValueError):
        return False
    if name.endswith("_pct") and got < 1:  # accept 0.29 as 29%
        got *= 100
    return abs(got - spec["answer"]) <= spec["tolerance"]


def grade(out: dict, key: dict, texts: dict) -> dict:
    rows = []
    for name, k in key["fields"].items():
        f = out.get("fields", {}).get(name, {})
        r = {"field": name,
             "value": check_value(f.get("value", ""), k),
             "quote": check_quote_found(f, texts),
             "support": check_support(f, k),
             "period": check_period(f, k)}
        r["pass"] = all([r["value"], r["quote"], r["support"], r["period"]])
        r["extracted"], r["expected"] = f.get("value", "MISSING"), k["answer"]
        rows.append(r)
    math = [{"field": f"headroom.{n}", "pass": check_headroom(out.get("headroom", {}), n, s)}
            for n, s in key["headroom"].items()]
    return {"fields": rows, "math": math}


def load_texts() -> dict:
    return {name: norm(path.read_text()) for name, path in SOURCES.items()}


def main() -> int:
    key = json.loads((ROOT / "eval" / "answer_key.json").read_text())
    out = json.loads((ROOT / "output" / "terms.json").read_text())
    result = grade(out, key, load_texts())
    blind = "--blind" in sys.argv

    for r in result["fields"]:
        failed = [c for c in ("value", "quote", "support", "period") if not r[c]]
        line = f"{'PASS' if r['pass'] else 'FAIL'}  {r['field']:<22}"
        if failed:
            line += "  failed: " + ", ".join(failed)
            if not blind:
                line += f"  (got: {r['extracted']} | expected: {r['expected']})"
        print(line)
    for m in result["math"]:
        print(f"{'PASS' if m['pass'] else 'FAIL'}  {m['field']}")

    nf = sum(r["pass"] for r in result["fields"])
    nm = sum(m["pass"] for m in result["math"])
    print(f"\nFields fully correct: {nf}/{len(result['fields'])}   Headroom math: {nm}/{len(result['math'])}")

    if "--write-badge" in sys.argv:  # the page badge comes from this run, never typed by hand
        badges = {"BADGE": f"{nf} / {len(result['fields'])}",
                  "BADGE2": f"{nf}/{len(result['fields'])} fields fully correct, {nm}/{len(result['math'])} headroom numbers"}
        for path in (ROOT / "public" / "index.html", ROOT / "README.md"):
            text = path.read_text()
            for tag, val in badges.items():
                text = re.sub(rf"<!--{tag}-->.*?<!--/{tag}-->", f"<!--{tag}-->{val}<!--/{tag}-->", text)
            path.write_text(text)
        print("Badge written to public/index.html and README.md")
    return 0 if nf == len(result["fields"]) and nm == len(result["math"]) else 1


if __name__ == "__main__":
    sys.exit(main())
