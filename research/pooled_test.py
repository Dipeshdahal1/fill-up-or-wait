"""Does training on 42 other Midwest cities improve the Columbus forecast?

Run from the project folder: python -m research.pooled_test
Needs research/data/aaa_metro_regular_midwest.csv (see SOURCES.md).
Cities, features and settings were fixed in PLAN.md before the test year was scored.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.backtest import daily_paid, lag_prices, results_table
from src.data import JUMP, build_features, daily_changes, load_prices
from src.model import (ONE_DAY, TEST_START, block_bootstrap, break_even_cutoff,
                       training_rows, walk_forward)

METROS = Path(__file__).parent / "data" / "aaa_metro_regular_midwest.csv"
SCREEN_START, SCREEN_END = pd.Timestamp("2024-09-10"), pd.Timestamp("2025-01-15")
NUMBERS = ["days_since_jump", "drop_from_peak"]
CATEGORIES = ["tomorrow_weekday", "city"]
FEATURES = NUMBERS + ["jumped_today"] + CATEGORIES


def city_features(prices, city):
    """The project's features, plus whether the price jumped today."""
    features = build_features(prices)
    jumped = daily_changes(prices) >= JUMP
    features["jumped_today"] = jumped.reindex(features.index, fill_value=False).astype(int)
    return features.assign(city=city)


def cycles(prices):
    """True if a city had frequent jumps and mostly falling days before 2025-01-15."""
    early = prices[(prices.index >= SCREEN_START) & (prices.index < SCREEN_END)]
    changes = daily_changes(early) if len(early) > 5 else pd.Series(dtype=float)
    return len(changes) >= 40 and (changes >= JUMP).mean() >= 0.08 and changes.median() < 0


def load_panel():
    """Columbus plus every other Midwest city that passes the cycle screen."""
    table = pd.read_csv(METROS, parse_dates=["date"]).drop_duplicates(["state", "metro", "date"])
    panel = [city_features(load_prices(), "Columbus-OH")]
    for (state, metro), rows in table.groupby(["state", "metro"]):
        prices = rows.set_index("date")["regular"].sort_index().rename("price")
        if (state, metro) != ("OH", "Columbus") and cycles(prices):
            panel.append(city_features(prices, f"{metro}-{state}"))
    return pd.concat(panel)


def make_pooled_model():
    columns = make_column_transformer(
        (StandardScaler(), NUMBERS), ("passthrough", ["jumped_today"]),
        (OneHotEncoder(handle_unknown="ignore"), CATEGORIES))
    return make_pipeline(columns, LogisticRegression(max_iter=2000))


def pooled_chance(panel, day):
    """Chance of a Columbus jump the day after `day`, using only what was known by then."""
    train = training_rows(panel, day).dropna(subset=NUMBERS)
    today = panel[(panel["city"] == "Columbus-OH") & (panel.index == day)]
    model = make_pooled_model().fit(train[FEATURES], train["jump_tomorrow"])
    return model.predict_proba(today[FEATURES])[0, 1]


def compare(days):
    for name in ["weekday", "model", "pooled"]:
        gap = block_bootstrap((days[name] - days["actual"]) ** 2 - (days["weekday"] - days["actual"]) ** 2)
        print(f"  {name:8s} Brier {brier_score_loss(days['actual'], days[name]):.4f}"
              f"  AUC {roc_auc_score(days['actual'], days[name]):.3f}"
              f"  vs weekday {gap['mean']:+.4f} ({gap['low']:+.4f} to {gap['high']:+.4f})")


def main():
    prices, panel = load_prices(), load_panel()
    print(f"{panel['city'].nunique()} cities")
    columbus = panel[panel["city"] == "Columbus-OH"]
    days = walk_forward(columbus)
    days["pooled"] = [pooled_chance(panel, day) for day in days.index]

    # Leakage check: deleting everything after a day must not change its forecast.
    for day in days.index[::40]:
        assert np.isclose(days.loc[day, "pooled"], pooled_chance(panel[panel.index <= day], day))
    print("Leakage check passed")

    scored = days.dropna(subset=["actual"])
    after = columbus["jumped_today"].reindex(scored.index) == 1
    for title, part in [("All days", scored), ("No jump today", scored[~after]), ("Jumped today", scored[after])]:
        print(f"{title}: {len(part)} days, {int(part['actual'].sum())} jumps")
        compare(part)

    cutoff = break_even_cutoff(training_rows(columbus, TEST_START))
    warned = scored["pooled"] >= cutoff
    print(f"Warnings {warned.sum()}, jumps caught {int(scored.loc[warned, 'actual'].sum())} of {int(scored['actual'].sum())}")
    pump = lag_prices(prices)
    paid = daily_paid(pump[pump.index >= TEST_START],
                      {name: days[name] >= cutoff for name in ["model", "weekday", "pooled"]})
    print(pd.DataFrame(results_table(paid)).round(2).to_string(index=False))
    print(f"Newest forecast ({days.index[-1] + ONE_DAY:%Y-%m-%d}): {days['pooled'].iloc[-1]:.0%}")


if __name__ == "__main__":
    main()
