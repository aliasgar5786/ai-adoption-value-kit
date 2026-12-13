import pathlib
import yaml
from adoptkit.score import load, play, score_account

ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "config.yaml").read_text())
ACCTS, WEEKS = load(ROOT / "data")


def test_score_uses_only_past_weeks():
    rows = WEEKS["AC000"]
    a = score_account(rows, 13, CFG)
    future = [dict(r, wau=0) if r["week"] > 13 else r for r in rows]
    assert score_account(future, 13, CFG) == a


def test_score_range_and_stage():
    for aid, rows in WEEKS.items():
        s = score_account(rows, 20, CFG)
        assert 0 <= s["score"] <= 100 and s["stage"] in ("At risk", "Adopting", "Expanding")


def test_plays_cover_shallow_usage():
    s = {"score": 50, "parts": {"breadth": 0.8, "progression": 0.2, "trend": 0.5, "sponsor": 1.0},
         "tickets_per_week": 0, "use_cases_in_use": ["summarize"]}
    assert any("shallow" in p for p in play(s))


def test_scorer_never_reads_outcomes():
    src = (ROOT / "adoptkit/score.py").read_text() + (ROOT / "adoptkit/review.py").read_text()
    assert "outcomes" not in src
