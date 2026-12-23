"""Estimate P(average price jumps 5+ cents tomorrow) and test it honestly.

The model learns from 43 Midwest cities. Every test day is predicted by a model that has only seen earlier days.
Run with `python3 -m src.model`. Writes results/predictions.csv and summary.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (brier_score_loss, log_loss, precision_score,
                             recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import FEATURES, HOME, load_panel

RESULTS = Path(__file__).resolve().parents[1] / "results"

# Daily data restarts on 2024-09-10 after a 221-day hole, so "days since the
# last jump" is unknown until the first jump we actually see, on 2024-09-18.
TRAIN_START = pd.Timestamp("2024-09-18")
# Chosen before looking at any score: one full year of data comes first, so
# the first model has seen every season.
TEST_START = pd.Timestamp("2025-09-10")

ONE_DAY = pd.Timedelta(days=1)
WEEKDAY_PRIOR_DAYS = 10  # pulls each weekday's rate toward the overall rate
BLOCK_DAYS = 28  # about two typical price cycles


def make_model():
    """Logistic regression with scikit-learn's default settings, not tuned."""
    columns = make_column_transformer(
        (StandardScaler(), ["days_since_jump", "drop_from_peak"]),
        ("passthrough", ["jumped_today"]),
        (OneHotEncoder(handle_unknown="ignore"), ["tomorrow_weekday", "city"]),
    )
    return make_pipeline(columns, LogisticRegression(max_iter=2000))


def training_rows(features, day):
    """Rows whose outcome was known before `day` began.

    A row's outcome is the next day's price, so the row must be 2+ days old.
    """
    known = features.index + ONE_DAY < day
    recent = features.index >= TRAIN_START
    return features[known & recent].dropna(subset=["jump_tomorrow", "days_since_jump"])


def columbus_only(panel):
    return panel[panel["city"] == HOME]


def fit_model(panel, day):
    """The model as it would have been on `day`, trained on earlier days only."""
    train = training_rows(panel, day)
    return make_model().fit(train[FEATURES], train["jump_tomorrow"])


def jump_chance(panel, day):
    """Chance that Columbus jumps the day after `day`, from what was known on `day`."""
    today = columbus_only(panel).loc[[day]]
    return fit_model(panel, day).predict_proba(today[FEATURES])[0, 1]


def weekday_rate(train, weekday):
    """Share of past days with a jump on this weekday, smoothed for small counts."""
    jumps = train.loc[train["tomorrow_weekday"] == weekday, "jump_tomorrow"]
    base = train["jump_tomorrow"].mean()
    return (jumps.sum() + WEEKDAY_PRIOR_DAYS * base) / (len(jumps) + WEEKDAY_PRIOR_DAYS)


def walk_forward(panel, start=TEST_START):
    """Predict each Columbus day from `start` on, refitting every day on the past only.

    The two baselines use Columbus alone.
    """
    features = columbus_only(panel)
    rows = []
    for day in features.index[features.index >= start]:
        train = training_rows(features, day)
        today = features.loc[[day]]
        rows.append({
            "date": day,
            "model": jump_chance(panel, day),
            "weekday": weekday_rate(train, today["tomorrow_weekday"].iloc[0]),
            "constant": train["jump_tomorrow"].mean(),
            "actual": today["jump_tomorrow"].iloc[0],
        })
    return pd.DataFrame(rows).set_index("date")


def break_even_cutoff(train):
    """Jump probability at which filling up today and waiting a day cost the same.

    Waiting costs `rise` if a jump comes and saves `fall` if not, so fill up
    when p * rise > (1 - p) * fall, which means p > fall / (rise + fall).
    """
    jumped = train["jump_tomorrow"] == 1
    rise = train.loc[jumped, "change_tomorrow"].mean()
    fall = -train.loc[~jumped, "change_tomorrow"].mean()
    return fall / (rise + fall)


def block_bootstrap(values, block=BLOCK_DAYS, repeats=5000, seed=0):
    """Mean and 95% range, resampling runs of days because neighbours are related."""
    values = np.asarray(values)
    n = len(values)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, size=(repeats, int(np.ceil(n / block))))
    # Blocks that run off the end wrap around, so every day is equally likely.
    picks = (starts[:, :, None] + np.arange(block)) % n
    means = values[picks.reshape(repeats, -1)[:, :n]].mean(axis=1)
    low, high = np.percentile(means, [2.5, 97.5])
    return {"mean": values.mean(), "low": low, "high": high}


def calibration_table(predicted, actual, bins=5):
    """Split days into equal-sized groups by prediction and compare with reality."""
    group = pd.qcut(predicted.rank(method="first"), bins, labels=False)
    table = pd.DataFrame({"predicted": predicted, "actual": actual}).groupby(group)
    return table.mean().assign(n=table.size()).to_dict("records")


def summarise(predictions, cutoff):
    """Score the model and both baselines on exactly the same days."""
    scored = predictions.dropna(subset=["actual"])
    actual = scored["actual"]
    scores = {}
    for name in ["model", "weekday", "constant"]:
        scores[name] = {
            "brier": brier_score_loss(actual, scored[name]),
            "log_loss": log_loss(actual, scored[name]),
            "auc": roc_auc_score(actual, scored[name]),
        }
    # Negative means the model's squared error is smaller than the baseline's.
    difference = (scored["model"] - actual) ** 2 - (scored["weekday"] - actual) ** 2
    says_jump = scored["model"] >= cutoff
    return {
        "test_start": f"{scored.index[0]:%Y-%m-%d}",
        "test_end": f"{scored.index[-1]:%Y-%m-%d}",
        "n_test_days": len(scored),
        "n_test_jumps": int(actual.sum()),
        "cutoff": cutoff,
        "scores": scores,
        "brier_diff_vs_weekday": block_bootstrap(difference),
        "precision": precision_score(actual, says_jump),
        "recall": recall_score(actual, says_jump),
        "n_jump_warnings": int(says_jump.sum()),
        "calibration": calibration_table(scored["model"], actual),
    }


def main():
    panel = load_panel()
    features = columbus_only(panel)
    predictions = walk_forward(panel)
    cutoff = break_even_cutoff(training_rows(features, TEST_START))
    summary = summarise(predictions, cutoff)

    today = predictions.iloc[-1]
    summary["latest"] = {
        "as_of": f"{today.name:%Y-%m-%d}",
        "price": features["price"].iloc[-1],
        "jump_probability": today["model"],
        "advice": "fill up" if today["model"] >= cutoff else "wait",
    }

    RESULTS.mkdir(exist_ok=True)
    predictions.dropna(subset=["actual"]).to_csv(RESULTS / "predictions.csv")
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
