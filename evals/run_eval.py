"""Does the health score find renewal risk earlier and better than seat utilization alone?

Outcomes (renewed at week 26) are only read here, never by the scorer. python evals/run_eval.py -> evals/RESULTS.md
"""
import csv, pathlib, random, sys
import yaml
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adoptkit.score import load, score_account

cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
accts, weeks = load(ROOT / "data")
out = {r["account_id"]: r for r in csv.DictReader(open(ROOT / "data/outcomes.csv"))}


def auc(scores, labels):
    """P(a renewing account scores higher than a churning one); ties count half."""
    pos = [s for s, l in zip(scores, labels) if l]; neg = [s for s, l in zip(scores, labels) if not l]
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def boot_ci(scores, labels, n=2000, seed=1):
    R = random.Random(seed); idx = list(range(len(scores))); xs = []
    for _ in range(n):
        b = [R.choice(idx) for _ in idx]; lab = [labels[i] for i in b]
        if 0 < sum(lab) < len(lab): xs.append(auc([scores[i] for i in b], lab))
    xs.sort(); return xs[int(.025 * len(xs))], xs[int(.975 * len(xs))]


def flag_capture(scores, labels, arr, k=0.25):
    """Flag the lowest-scoring quarter of accounts: share of churned accounts and churned ARR caught."""
    order = sorted(range(len(scores)), key=lambda i: scores[i])[: int(k * len(scores))]
    churn = [i for i, l in enumerate(labels) if not l]
    return sum(i in order for i in churn), len(churn), sum(arr[i] for i in order if not labels[i]), sum(arr[i] for i in churn)


ids = sorted(weeks)
labels = [int(out[a]["renewed"]) for a in ids]
arr = [int(accts[a]["arr_usd"]) for a in ids]
types = [out[a]["hidden_type"] for a in ids]
L = ["# Results", "", f"120 synthetic accounts, {len(labels) - sum(labels)} did not renew at week 26. "
     "Higher score should mean more likely to renew. AUC 0.5 = coin flip, 1.0 = perfect ranking. 95% bootstrap intervals.", "",
     "| Week scored | Signal | AUC (renewal) | Churned accounts in the flagged bottom 25% | Churned ARR caught |", "|---|---|---|---|---|"]
for wk in (8, 13, 20):
    S = [score_account(weeks[a], wk, cfg) for a in ids]
    for name, xs in (("Seat utilization (WAU / seats)", [s["seat_utilization"] for s in S]),
                     ("Health score (config.yaml)", [s["score"] for s in S])):
        lo, hi = boot_ci(xs, labels); c, n, ca, ct = flag_capture(xs, labels, arr)
        L.append(f"| {wk} | {name} | {auc(xs, labels):.2f} ({lo:.2f} to {hi:.2f}) | {c}/{n} | {ca / ct:.0%} |")
S13 = [score_account(weeks[a], 13, cfg) for a in ids]
L += ["", "## The traps, at week 13", "", "Median rank among 120 accounts (1 = lowest, most at risk) by hidden account type:", "",
      "| Account type (hidden from the scorer) | Accounts | Renewed | Seat utilization rank | Health score rank |", "|---|---|---|---|---|"]
def ranks(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0] * len(xs)
    for k, i in enumerate(o): r[i] = k + 1
    return r
ru, rh = ranks([s["seat_utilization"] for s in S13]), ranks([s["score"] for s in S13])
med = lambda v: sorted(v)[len(v) // 2]
for t in ["busy_shelfware", "fading", "small_but_deep", "late_bloomer", "steady", "strong"]:
    ix = [i for i in range(120) if types[i] == t]
    L.append(f"| {t} | {len(ix)} | {sum(labels[i] for i in ix)} | {med([ru[i] for i in ix])} | {med([rh[i] for i in ix])} |")
L += ["", "## Stage calibration, week 20", "", "| Stage | Accounts | Renewed |", "|---|---|---|"]
S20 = [score_account(weeks[a], 20, cfg) for a in ids]
for st in ["At risk", "Adopting", "Expanding"]:
    ix = [i for i in range(120) if S20[i]["stage"] == st]
    L.append(f"| {st} | {len(ix)} | {sum(labels[i] for i in ix)}/{len(ix)} |")
(ROOT / "evals/RESULTS.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
