"""Load gas prices and build one row of features per city and day.

The model learns from Columbus and 42 other Midwest cities with the same cycle. Each row uses only prices known by the end of that day. The target looks one
day ahead: did the average price jump by 5 cents or more tomorrow?
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "columbus_gas.csv"
MIDWEST_FILE = DATA_FILE.with_name("midwest_gas.csv")
JUMP = 0.05  # dollars per gallon
HOME = "Columbus-OH"
FEATURES = ["days_since_jump", "drop_from_peak", "jumped_today", "tomorrow_weekday", "city"]

# Cities were chosen once, using only prices from before the test period.
SCREEN_START, SCREEN_END = "2024-09-10", "2025-01-14"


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


def build_features(prices, city=HOME):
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
    df["jumped_today"] = (daily_changes(prices) >= JUMP).reindex(prices.index, fill_value=False).astype(int)
    df["tomorrow_weekday"] = (dates.dt.day_of_week + 1) % 7  # 0 = Monday

    tomorrow = prices.reindex(prices.index + pd.Timedelta(days=1)).to_numpy()
    change = np.round(tomorrow - prices.to_numpy(), 4)
    df["change_tomorrow"] = change
    df["jump_tomorrow"] = np.where(np.isnan(change), np.nan, change >= JUMP)
    df["city"] = city
    return df


def has_cycle(prices):
    """True if a city had jumps on 8%+ of days and mostly small drops in between."""
    changes = daily_changes(prices[SCREEN_START:SCREEN_END])
    return len(changes) >= 40 and (changes >= JUMP).mean() >= 0.08 and changes.median() < 0


def load_panel():
    """Feature rows for Columbus and every other Midwest city that cycles."""
    table = pd.read_csv(MIDWEST_FILE, parse_dates=["date"])
    table["city"] = table["metro"] + "-" + table["state"]
    panel = [build_features(load_prices())]
    for city, rows in table[table["city"] != HOME].groupby("city"):
        prices = rows.set_index("date")["regular_usd_per_gallon"].sort_index().rename("price")
        if has_cycle(prices):
            panel.append(build_features(prices, city))
    return pd.concat(panel)


if __name__ == "__main__":
    prices = load_prices()
    changes = daily_changes(prices)
    jumps = changes[changes >= JUMP]
    print(f"{len(prices)} days, {prices.index[0]:%Y-%m-%d} to {prices.index[-1]:%Y-%m-%d}")
    print(f"{len(changes)} back-to-back pairs: {(changes > 0).sum()} up, {(changes < 0).sum()} down")
    print(f"{len(jumps)} jumps of 5+ cents ({len(jumps) / len(changes):.1%})")
    print(jumps.index.day_name().value_counts().to_string())
