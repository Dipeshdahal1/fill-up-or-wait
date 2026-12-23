"""Predict the next day's jump and keep a public record of every guess.

Run `python -m src.predict` (add --offline to skip downloading new prices).
It also writes assets/app.json, which the app reads. Each forecast is written to results/forecast_log.csv once and never changed.
The log names the model, so an upgrade never overwrites an older guess.
"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from src import fetch_data
from src.data import JUMP, load_panel, load_prices
from src.model import (TEST_START, break_even_cutoff, columbus_only, jump_chance,
                       training_rows)
from src.outlook import live_outlook

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "results" / "forecast_log.csv"
APP_FILE = ROOT / "assets" / "app.json"
MODEL = "43 cities"
COLUMNS = ["made_at", "model", "forecast_for", "jump_probability", "cutoff", "advice"]


def forecast(panel):
    """Forecast for the day after the newest price."""
    features = columbus_only(panel)
    last = features.index[-1]
    chance = jump_chance(panel, last)
    cutoff = break_even_cutoff(training_rows(features, TEST_START))
    return {
        "model": MODEL,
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


def write_app_file(prices, panel, cutoff):
    """Everything the app shows: past prices, and the next 7 days."""
    week = [{"date": f"{row.date:%Y-%m-%d}", "chance": round(row.chance, 4),
             "low": round(row.low, 3), "high": round(row.high, 3)}
            for row in live_outlook(panel).itertuples()]
    APP_FILE.write_text(json.dumps({
        "as_of": f"{prices.index[-1]:%Y-%m-%d}",
        "cutoff": float(cutoff),
        "week": week,
        "prices": {f"{day:%Y-%m-%d}": price for day, price in prices.items()},
    }, separators=(",", ":")) + "\n")


def main():
    if "--offline" not in sys.argv:
        fetch_data.main()
    prices = load_prices()
    panel = load_panel()
    new = forecast(panel)
    log = read_log()
    if (MODEL, new["forecast_for"]) not in {(row["model"], row["forecast_for"]) for row in log}:
        log.append({"made_at": datetime.now().astimezone().isoformat(timespec="minutes"), **new})
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(log)

    print("Working out the next 7 days...")
    write_app_file(prices, panel, new["cutoff"])
    print(f"Forecast for {new['forecast_for']}: {float(new['jump_probability']):.0%} "
          f"chance of a jump. Advice: {new['advice']}.")
    for row in log:
        jumped = outcome(prices, row["forecast_for"])
        result = "not known yet" if jumped is None else ("jumped" if jumped else "no jump")
        print(f"  {row['forecast_for']}  {row['model']:9s} said {float(row['jump_probability']):.0%}  -> {result}")


if __name__ == "__main__":
    main()
