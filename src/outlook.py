"""Look 7 days ahead by playing the one-day model forward many times.

Each run is one possible week. Every day the model gives the chance of a jump, a
random draw decides whether it happens, and the price moves by a change picked from
real past days. The chance shown for a day is the share of runs that jumped on it,
and the likely range starts as the middle 80% of the runs' prices.

Real price moves come in streaks, which the runs miss, so that range is too narrow.
We stretch it until it would have held 80% of recent prices.

Run `python -m src.outlook` to test it on past weeks. Writes results/outlook.json.
"""
import json

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss

from src.data import FEATURES, JUMP, load_panel
from src.model import (ONE_DAY, RESULTS, TEST_START, block_bootstrap, columbus_only,
                       fit_model, training_rows, weekday_rate)

DAYS = 7
RUNS = 4000
FIRST_CHECK = pd.Timestamp("2025-01-15")  # four months of training data come first
RECENT = 120  # past forecasts used to set the stretch


def simulate_week(model, today, past, runs=RUNS, seed=0):
    """Jumps and prices for `runs` possible weeks, each an array of runs x days."""
    rng = np.random.default_rng(seed)
    changes = past["change_tomorrow"].to_numpy()
    jump_sizes, small_moves = changes[changes >= JUMP], changes[changes < JUMP]

    state = pd.DataFrame({name: np.repeat(today[name], runs) for name in FEATURES})
    price = np.full(runs, today["price"])
    jumps, prices = np.zeros((runs, DAYS), dtype=bool), np.zeros((runs, DAYS))
    for day in range(DAYS):
        chance = model.predict_proba(state)[:, 1]
        jumped = rng.random(runs) < chance
        move = np.where(jumped, rng.choice(jump_sizes, runs), rng.choice(small_moves, runs))
        price = price + move
        jumps[:, day], prices[:, day] = jumped, price
        # The same bookkeeping as src.data: a jump starts a new cycle.
        state["days_since_jump"] = np.where(jumped, 0, state["days_since_jump"] + 1)
        state["drop_from_peak"] = np.where(jumped, 0, np.maximum(state["drop_from_peak"] - move, 0))
        state["jumped_today"] = jumped.astype(int)
        state["tomorrow_weekday"] = (state["tomorrow_weekday"] + 1) % 7
    return jumps, prices


def outlook(panel, day, runs=RUNS):
    """One row per day ahead: chance of a jump, and the likely price range."""
    columbus = columbus_only(panel)
    model = fit_model(panel, day)
    jumps, prices = simulate_week(model, columbus.loc[day], training_rows(columbus, day), runs)
    low, middle, high = np.percentile(prices, [10, 50, 90], axis=0)
    chance = jumps.mean(axis=0)
    # Tomorrow needs no simulation, so use the model's exact answer.
    chance[0] = model.predict_proba(columbus.loc[[day]][FEATURES])[0, 1]
    return pd.DataFrame({"date": [day + ONE_DAY * (i + 1) for i in range(DAYS)],
                         "chance": chance, "low": low, "middle": middle, "high": high})


def past_outlooks(panel, start):
    """What the 7-day forecast said on each day from `start`, next to what happened."""
    columbus = columbus_only(panel)
    rows = []
    for made in columbus.index[(columbus.index >= start) & (columbus.index < columbus.index[-1])]:
        train = training_rows(columbus, made)
        for ahead, row in enumerate(outlook(panel, made, runs=1000).itertuples(), start=1):
            if row.date in columbus.index:
                rows.append({"made": made, "ahead": ahead, **row._asdict(),
                             "price": columbus.loc[row.date, "price"],
                             "actual": columbus["jump_tomorrow"].get(row.date - ONE_DAY, np.nan),
                             "weekday": weekday_rate(train, row.date.dayofweek)})
    return pd.DataFrame(rows)


def stretch(past, ahead, day):
    """How much wider the range must be to have held 80% of the prices known by `day`."""
    known = past[(past["ahead"] == ahead) & (past["date"] <= day)].tail(RECENT)
    side = np.where(known["price"] >= known["middle"], known["high"], known["low"]) - known["middle"]
    return np.quantile((known["price"] - known["middle"]) / side, 0.8)


def stretched(row, factor):
    return (row["middle"] + factor * (row["low"] - row["middle"]),
            row["middle"] + factor * (row["high"] - row["middle"]))


def live_outlook(panel):
    """The forecast the app shows, with its price ranges stretched."""
    day = columbus_only(panel).index[-1]
    past = past_outlooks(panel, day - pd.Timedelta(days=200))
    week = outlook(panel, day)
    for i in week.index:
        week.loc[i, ["low", "high"]] = stretched(week.loc[i], stretch(past, i + 1, day))
    return week


def main():
    past = past_outlooks(load_panel(), FIRST_CHECK)
    test = past[past["made"] >= TEST_START].copy()
    ranges = [stretched(row, stretch(past, row["ahead"], row["made"])) for _, row in test.iterrows()]
    test["low"], test["high"] = zip(*ranges)
    test["in_range"] = test["price"].between(test["low"], test["high"])

    scores = []
    for ahead, days in test.groupby("ahead"):
        known = days.dropna(subset=["actual"])
        gap = block_bootstrap((known["chance"] - known["actual"]) ** 2
                              - (known["weekday"] - known["actual"]) ** 2)
        scores.append({"days_ahead": ahead, "n": len(known),
                       "brier": brier_score_loss(known["actual"], known["chance"]),
                       "weekday_brier": brier_score_loss(known["actual"], known["weekday"]),
                       "gap": gap["mean"], "gap_low": gap["low"], "gap_high": gap["high"],
                       "price_in_range": days["in_range"].mean(),
                       "range_width": (days["high"] - days["low"]).mean()})
    table = pd.DataFrame(scores)
    (RESULTS / "outlook.json").write_text(json.dumps(table.to_dict("records"), indent=2))
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
