"""Write the page's "every extracted term" table from the graded run (output/terms.json).

The table used to be typed by hand from an earlier extraction, so it could drift
from what the grader actually scored. Now it is generated, the same way the
score badge is, and eval/trap_tests.py fails if the page and the run disagree.

Run from the repo root:  python3 eval/render_page.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "public" / "index.html"
RUN = ROOT / "output" / "terms.json"

LABELS = {
    "facility_size": "Facility size",
    "accordion_max": "Accordion max",
    "availability_end": "Revolving period ends",
    "maturity_date": "Maturity",
    "admin_agent": "Admin agent",
    "margin_sofr_base": "SOFR margin",
    "margin_sofr_stepdowns": "Margin step-downs",
    "commitment_fee": "Commitment fee",
    "min_equity": "Min equity",
    "min_equity_prior": "Min equity (prior)",
    "min_asset_coverage": "Min asset coverage",
    "change_in_control": "Change of control",
    "net_assets_q3": "Net assets",
    "asset_coverage_q3": "Asset coverage",
    "revolver_drawn_q3": "Revolver drawn",
    "letters_of_credit_q3": "Letters of credit",
    "debt_principal_q3": "Total debt principal",
}
SOURCES = {"revolver": "Revolver", "10q": "10-Q"}


def render(run: dict) -> str:
    rows = ["<table>",
            "  <tr><th>Field</th><th>Value (as graded)</th><th>Exact quote(s) from the filing</th></tr>"]
    for fid, label in LABELS.items():
        f = run["fields"][fid]
        quotes = f["quote"] if isinstance(f["quote"], list) else [f["quote"]]
        q = " + ".join(f'<span class="q">{html.escape(x)}</span>' for x in quotes)
        where = f'{SOURCES.get(f["source"], f["source"])}, {f["section"]}'
        rows.append(f'  <tr><td>{label}</td><td>{html.escape(f["value"])}</td>'
                    f'<td>{q} <span class="muted small">({html.escape(where)})</span></td></tr>')
    rows.append("</table>")
    return "\n".join(rows)


def block(page: str) -> str:
    m = re.search(r"<!--QUOTES-->\n(.*?)\n<!--/QUOTES-->", page, re.S)
    return m.group(1) if m else ""


def main() -> None:
    run = json.loads(RUN.read_text())
    page = PAGE.read_text()
    new = re.sub(r"<!--QUOTES-->\n.*?\n<!--/QUOTES-->",
                 lambda _: f"<!--QUOTES-->\n{render(run)}\n<!--/QUOTES-->", page, flags=re.S)
    PAGE.write_text(new)
    print(f"Quote table written to {PAGE.relative_to(ROOT)} from {RUN.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
