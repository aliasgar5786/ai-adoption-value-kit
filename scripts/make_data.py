"""Synthetic telemetry for a fictional enterprise AI assistant product ("Lumen") sold to 120 accounts.

Each account has a hidden "value realized" path. What a CSM can see each week: seats, weekly active users,
AI actions by use case (summarize, draft, search, agent_workflow, analytics), executive sponsor logins, and
support tickets. Renewal (week 26) depends on the hidden value, not on any single visible metric.
Deliberate traps, as in real books of business:
  - "busy shelfware": many logins, actions stuck on one shallow use case, value low
  - "small but deep": few seats active, several use cases including agent workflows, value high
  - "late bloomer": slow start, strong second quarter
Seed 21. Writes data/weekly.csv, data/accounts.csv, data/outcomes.csv (outcomes kept apart from the scorer).
"""
import csv, math, pathlib, random

R = random.Random(21)
ROOT = pathlib.Path(__file__).resolve().parents[1]
USE = ["summarize", "draft", "search", "agent_workflow", "analytics"]
DEPTH = {"summarize": 0.5, "draft": 0.8, "search": 0.6, "agent_workflow": 2.0, "analytics": 1.5}  # value per action, hidden
IND = ["Logistics", "Insurance", "Healthcare", "Retail", "Software", "Manufacturing", "Legal"]
TYPES = ["steady", "busy_shelfware", "small_but_deep", "late_bloomer", "fading", "strong"]


def main():
    accts, weekly, outcomes = [], [], []
    for i in range(120):
        t = R.choices(TYPES, weights=[30, 15, 12, 12, 16, 15])[0]
        seats = R.choice([50, 80, 120, 200, 300, 500, 800])
        aid = f"AC{i:03d}"
        accts.append({"account_id": aid, "industry": R.choice(IND), "seats": seats, "arr_usd": seats * R.choice([360, 420, 480])})
        base_act = {"steady": .45, "busy_shelfware": .75, "small_but_deep": .18, "late_bloomer": .15, "fading": .55, "strong": .7}[t]
        n_uses = {"steady": 3, "busy_shelfware": 1, "small_but_deep": 4, "late_bloomer": 3, "fading": 2, "strong": 4}[t]
        uses = ["summarize"] + R.sample(USE[1:], n_uses - 1) if n_uses > 1 else [R.choice(["summarize", "search"])]
        if t in ("small_but_deep", "strong") and "agent_workflow" not in uses:
            uses[-1] = "agent_workflow"
        value = 0.0
        for w in range(1, 27):
            if t == "late_bloomer":
                act = base_act + (0.45 if w > 12 else 0.02 * w)
            elif t == "fading":
                act = base_act * (1.0 if w < 8 else max(0.25, 1 - 0.05 * (w - 8)))
            else:
                act = base_act * (0.6 + 0.4 * min(1, w / 6))
            wau = max(1, int(seats * min(0.95, act * R.uniform(0.85, 1.15))))
            row = {"account_id": aid, "week": w, "seats": seats, "wau": wau}
            wv = 0
            for u in USE:
                on = u in uses and (t != "late_bloomer" or u == "summarize" or w > 10)
                per_user = {"busy_shelfware": 1.5, "small_but_deep": 11.0}.get(t, 4.0) if on else 0
                n = int(wau * per_user * R.uniform(0.7, 1.3) * (0.4 if u == "agent_workflow" else 1)) if on else int(R.random() < .05)
                row[f"actions_{u}"] = n
                wv += n * DEPTH[u]
            row["sponsor_logins"] = int(R.random() < {"fading": .1, "busy_shelfware": .25}.get(t, .5))
            row["support_tickets"] = R.choice([0, 0, 0, 1, 2]) + (2 if t == "fading" and w > 14 else 0)
            weekly.append(row)
            value += wv / seats
        p = 1 / (1 + math.exp(-(value / 26 - 3.0) * 1.3))
        outcomes.append({"account_id": aid, "renewed": int(R.random() < p), "hidden_type": t})
    for name, rows in (("accounts", accts), ("weekly", weekly), ("outcomes", outcomes)):
        with open(ROOT / f"data/{name}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    import collections
    print(collections.Counter(o["hidden_type"] for o in outcomes), "renewal rate", sum(o["renewed"] for o in outcomes) / 120)
    for t in TYPES:
        xs = [o["renewed"] for o in outcomes if o["hidden_type"] == t]
        print(t, len(xs), round(sum(xs) / len(xs), 2))


if __name__ == "__main__":
    main()
