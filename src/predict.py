"""Predict the next day's jump and keep a public record of every guess.

Run `python -m src.predict` (add --offline to skip downloading new prices).
Each forecast is written to results/forecast_log.csv once and never changed.
"""
import csv
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from src import fetch_data
from src.data import FEATURES, JUMP, build_features, load_prices
from src.model import TEST_START, break_even_cutoff, make_model, training_rows

LOG = Path(__file__).resolve().parents[1] / "results" / "forecast_log.csv"
COLUMNS = ["made_at", "forecast_for", "jump_probability", "cutoff", "advice"]


def forecast(prices):
    """Forecast for the day after the newest price."""
    features = build_features(prices)
    last = features.index[-1]
    train = training_rows(features, last)
    model = make_model().fit(train[FEATURES], train["jump_tomorrow"])
    chance = model.predict_proba(features.loc[[last]][FEATURES])[0, 1]
    cutoff = break_even_cutoff(training_rows(features, TEST_START))
    return {
        "forecast_for": f"{last + pd.Timedelta(days=1):%Y-%m-%d}",
        "jump_probability": f"{chance:.3f}",
        "cutoff": f"{cutoff:.3f}",
        "advice": "fill up" if chance >= cutoff else "wait",
    }


def read_log():
    if not LOG.exists():
        return []
    with LOG.open(newline="") as handle:
        return list(csv.DictReader(handle))


def outcome(prices, day):
    """True or False once both prices are known, otherwise None."""
    day = pd.Timestamp(day)
    before = day - pd.Timedelta(days=1)
    if day not in prices.index or before not in prices.index:
        return None
    return round(prices[day] - prices[before], 4) >= JUMP


def main():
    if "--offline" not in sys.argv:
        fetch_data.main()
    prices = load_prices()
    new = forecast(prices)
    log = read_log()
    if new["forecast_for"] not in {row["forecast_for"] for row in log}:
        log.append({"made_at": datetime.now().astimezone().isoformat(timespec="minutes"), **new})
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(log)

    print(f"Forecast for {new['forecast_for']}: {float(new['jump_probability']):.0%} "
          f"chance of a jump. Advice: {new['advice']}.")
    for row in log:
        jumped = outcome(prices, row["forecast_for"])
        result = "not known yet" if jumped is None else ("jumped" if jumped else "no jump")
        print(f"  {row['forecast_for']}  said {float(row['jump_probability']):.0%}  -> {result}")


if __name__ == "__main__":
    main()
