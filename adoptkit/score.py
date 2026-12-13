"""Score each account's adoption at a given week, using only telemetry up to that week."""
from __future__ import annotations

import csv
import math
import pathlib
from collections import defaultdict

USE = ["summarize", "draft", "search", "agent_workflow", "analytics"]


def load(data_dir):
    d = pathlib.Path(data_dir)
    accts = {r["account_id"]: r for r in csv.DictReader(open(d / "accounts.csv"))}
    weeks = defaultdict(list)
    for r in csv.DictReader(open(d / "weekly.csv")):
        weeks[r["account_id"]].append({k: (v if k == "account_id" else int(v)) for k, v in r.items()})
    for a in weeks:
        weeks[a].sort(key=lambda r: r["week"])
    return accts, weeks


def score_account(rows: list[dict], at_week: int, cfg: dict) -> dict:
    hist = [r for r in rows if r["week"] <= at_week]
    win = hist[-cfg["window_weeks"]:]
    seats = hist[-1]["seats"]
    wau = sum(r["wau"] for r in win) / len(win)
    breadth = min(1.0, wau / seats)
    acts = sum(sum(r[f"actions_{u}"] for u in USE) for r in win) / max(1, sum(r["wau"] for r in win))
    depth = min(1.0, math.log1p(acts) / math.log1p(cfg["depth_full_marks"]))
    in_use = [u for u in USE if sum(r[f"actions_{u}"] >= cfg["sustained_actions_per_wau"] * r["wau"] for r in win) >= 3]
    prog_pts = sum(2 if u in cfg["advanced_use_cases"] else 1 for u in in_use)
    progression = min(1.0, prog_pts / 5)
    last6, prev6 = hist[-6:], hist[-12:-6]
    if prev6:
        a, b = sum(r["wau"] for r in last6) / len(last6), sum(r["wau"] for r in prev6) / len(prev6)
        trend = max(0.0, min(1.0, 0.5 + (a - b) / max(b, 1)))
    else:
        trend = 0.5
    sponsor = 1.0 if any(r["sponsor_logins"] for r in hist[-8:]) else 0.0
    tickets = sum(r["support_tickets"] for r in win) / len(win)
    w = cfg["weights"]
    parts = {"breadth": breadth, "depth": depth, "progression": progression, "trend": trend, "sponsor": sponsor}
    score = sum(w[k] * v for k, v in parts.items()) - cfg["ticket_penalty_per_week"] * tickets
    score = max(0.0, min(100.0, score))
    stage = next(s["name"] for s in cfg["stages"] if score <= s["max_score"])
    return {"score": round(score, 1), "stage": stage, "parts": {k: round(v, 2) for k, v in parts.items()},
            "seat_utilization": round(breadth, 2), "actions_per_active_user": round(acts, 1), "use_cases_in_use": in_use,
            "tickets_per_week": round(tickets, 1), "wau": round(wau), "seats": seats}


def play(s: dict) -> list[str]:
    """Recommended plays, plain rules a CSM can argue with."""
    p = []
    if s["parts"]["breadth"] >= 0.5 and s["parts"]["progression"] < 0.4:
        p.append("Busy but shallow: run a workflow lab to move teams from summarizing to a second, higher-value use case.")
    if s["parts"]["breadth"] < 0.3 and s["parts"]["progression"] >= 0.6:
        p.append("Small but deep: power users get real value. Turn them into champions and expand to their neighbouring teams.")
    if s["parts"]["trend"] < 0.35:
        p.append("Usage is falling: book a re-onboarding session this month and find out what changed (owner, process, a bug).")
    if not s["parts"]["sponsor"]:
        p.append("No executive sponsor seen in 8 weeks: send a 1-page value summary and ask for a 20-minute review.")
    if s["tickets_per_week"] >= 2:
        p.append("Support load is high: review open tickets with support before any expansion conversation.")
    if "agent_workflow" not in s["use_cases_in_use"] and s["score"] > 40:
        p.append("Ready for the next step: scope one agent workflow pilot with a measurable baseline.")
    return p or ["Healthy: keep the monthly cadence and capture one customer quote with a number in it."]
