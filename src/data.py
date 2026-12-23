"""Load Columbus gas prices and build one row of features per day.

Each row uses only prices known by the end of that day. The target looks one
day ahead: did the average price jump by 5 cents or more tomorrow?
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "columbus_gas.csv"
JUMP = 0.05  # dollars per gallon
FEATURES = ["days_since_jump", "drop_from_peak", "tomorrow_weekday"]


def load_prices(path=DATA_FILE):
    """Return daily prices as a Series indexed by date. Missing days stay missing."""
    df = pd.read_csv(path, parse_dates=["date"]).sort_values("date")
    prices = df.set_index("date")["regular_usd_per_gallon"].rename("price")
    if prices.index.has_duplicates or prices.isna().any():
        raise ValueError("Expected one valid price per date")
    return prices


def daily_changes(prices):
    """Price change from the day before, only where both days exist."""
    one_day_apart = prices.index.to_series().diff() == pd.Timedelta(days=1)
    return prices.diff()[one_day_apart].round(4)


def build_features(prices):
    """One row per day. `jump_tomorrow` is NaN when tomorrow's price is missing."""
    # Any rise of 5+ cents since the previous reading resets the cycle, even
    # across a gap, because the jump happened somewhere inside it.
    reset = prices.diff().round(4) >= JUMP
    cycle = reset.cumsum()
    dates = prices.index.to_series()

    cycle_start = dates.groupby(cycle).transform("first").where(cycle > 0)
    peak = prices.groupby(cycle).cummax()

    df = pd.DataFrame({"price": prices})
    df["days_since_jump"] = (dates - cycle_start).dt.days
    df["drop_from_peak"] = (peak - prices).round(4)
    df["tomorrow_weekday"] = (dates.dt.day_of_week + 1) % 7  # 0 = Monday

    tomorrow = prices.reindex(prices.index + pd.Timedelta(days=1)).to_numpy()
    change = np.round(tomorrow - prices.to_numpy(), 4)
    df["change_tomorrow"] = change
    df["jump_tomorrow"] = np.where(np.isnan(change), np.nan, change >= JUMP)
    return df


if __name__ == "__main__":
    prices = load_prices()
    changes = daily_changes(prices)
    jumps = changes[changes >= JUMP]
    print(f"{len(prices)} days, {prices.index[0]:%Y-%m-%d} to {prices.index[-1]:%Y-%m-%d}")
    print(f"{len(changes)} back-to-back pairs: {(changes > 0).sum()} up, {(changes < 0).sum()} down")
    print(f"{len(jumps)} jumps of 5+ cents ({len(jumps) / len(changes):.1%})")
    print(jumps.index.day_name().value_counts().to_string())
