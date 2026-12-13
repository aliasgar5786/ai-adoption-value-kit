"""Write an Adoption Value Review for each account and a portfolio summary.

python -m adoptkit.review --week 13   (mid-term review)   |   --week 20  (pre-renewal review)
"""
from __future__ import annotations

import argparse
import pathlib

import yaml

from .score import load, play, score_account

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", type=int, default=13)
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--out", default=str(ROOT / "reviews"))
    a = ap.parse_args(argv)
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    accts, weeks = load(a.data)
    out = pathlib.Path(a.out) / f"week{a.week:02d}"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for aid, rws in weeks.items():
        s = score_account(rws, a.week, cfg)
        ac = accts[aid]
        rows.append((aid, ac, s))
        md = [f"# Adoption Value Review: {aid} ({ac['industry']}), week {a.week}", "",
              f"**Health {s['score']}/100, {s['stage']}.** ARR ${int(ac['arr_usd']):,}, {s['seats']} seats.", "",
              "| Signal | Value | Points |", "|---|---|---|",
              f"| Seats active (last {cfg['window_weeks']} weeks) | {s['wau']} of {s['seats']} ({s['seat_utilization']:.0%}) | {cfg['weights']['breadth'] * s['parts']['breadth']:.0f}/{cfg['weights']['breadth']} |",
              f"| AI actions per active user per week | {s['actions_per_active_user']} | {cfg['weights']['depth'] * s['parts']['depth']:.0f}/{cfg['weights']['depth']} |",
              f"| Use cases in sustained use | {', '.join(s['use_cases_in_use']) or 'none'} | {cfg['weights']['progression'] * s['parts']['progression']:.0f}/{cfg['weights']['progression']} |",
              f"| Usage trend, last 6 weeks vs previous 6 | {'up' if s['parts']['trend'] > .55 else 'down' if s['parts']['trend'] < .45 else 'flat'} | {cfg['weights']['trend'] * s['parts']['trend']:.0f}/{cfg['weights']['trend']} |",
              f"| Executive sponsor active (8 weeks) | {'yes' if s['parts']['sponsor'] else 'no'} | {cfg['weights']['sponsor'] * s['parts']['sponsor']:.0f}/{cfg['weights']['sponsor']} |",
              f"| Support tickets per week | {s['tickets_per_week']} | -{cfg['ticket_penalty_per_week'] * s['tickets_per_week']:.0f} |", "",
              "## Recommended plays", ""] + [f"- {x}" for x in play(s)] + ["", "## To agree with the customer", "",
              "- One outcome metric they care about, with today's baseline (hours, cycle time, tickets closed).",
              "- Next review date and who attends from their side."]
        (out / f"{aid}.md").write_text("\n".join(md) + "\n")
    rows.sort(key=lambda r: r[2]["score"])
    arr_risk = sum(int(r[1]["arr_usd"]) for r in rows if r[2]["stage"] == "At risk")
    S = [f"# Portfolio adoption summary, week {a.week}", "",
         f"{len(rows)} accounts. At risk: {sum(r[2]['stage'] == 'At risk' for r in rows)} (${arr_risk:,} ARR). "
         f"Adopting: {sum(r[2]['stage'] == 'Adopting' for r in rows)}. Expanding: {sum(r[2]['stage'] == 'Expanding' for r in rows)}.", "",
         "| Account | Industry | ARR | Health | Stage | Seats active | First play |", "|---|---|---|---|---|---|---|"]
    for aid, ac, s in rows:
        S.append(f"| [{aid}](week{a.week:02d}/{aid}.md) | {ac['industry']} | ${int(ac['arr_usd']):,} | {s['score']} | {s['stage']} | {s['seat_utilization']:.0%} | {play(s)[0]} |")
    (pathlib.Path(a.out) / f"PORTFOLIO_week{a.week:02d}.md").write_text("\n".join(S) + "\n")
    print(S[2])


if __name__ == "__main__":
    main()
