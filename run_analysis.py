"""Run the Cricket Match Results Analysis and write reports/analysis_summary.md."""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from src.common import ROOT, ensure_dirs, markdown_table
from src.match_analysis import run_match_analysis


def main() -> int:
    ensure_dirs()
    print("=" * 72)
    print("CRICKET MATCH RESULTS ANALYSIS")
    print("=" * 72)
    try:
        results, notes = run_match_analysis()
    except FileNotFoundError as exc:
        print(f"\nDATASET NOT FOUND: {exc}")
        return 1

    for question, table in results.items():
        print("\n" + "-" * 72)
        print(question)
        print("-" * 72)
        print("No rows were produced." if table.empty else table.head(10).to_string(index=False))

    report = [
        "# Cricket Match Results Analysis - Analysis Summary",
        f"\nGenerated: {datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M IST')}",
        "\nThis report shows the first five rows of each question's result table. "
        "Full tables are in `results/match/` and charts in `results/figures/`.\n",
    ]
    for question, table in results.items():
        report.append(f"## {question}\n\n{markdown_table(table, max_rows=5)}\n")
    report.append("## Methodology and interpretation notes\n")
    report.extend(f"- {note}" for note in notes)

    out = ROOT / "reports" / "analysis_summary.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n" + "=" * 72)
    print(f"Completed {len(results)} result tables.")
    print(f"Report:  {out}")
    print(f"Tables:  {ROOT / 'results' / 'match'}")
    print(f"Charts:  {ROOT / 'results' / 'figures'}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
