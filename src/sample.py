"""Make the simulated prices that the online demo shows.

AAA's prices stay off the public site, so this invents a city. The trained model
decides each day's chance of a jump, a random draw decides whether it happens, and
the sizes of the moves are made up. The file runs to the end of 2029 and the app
shows it only up to yesterday, so the demo moves forward by itself every day.

Run `python -m src.sample`. Writes assets/sample.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import FEATURES, HOME, JUMP, load_panel
from src.model import TEST_START, break_even_cutoff, columbus_only, fit_model, training_rows

FILE = Path(__file__).resolve().parents[1] / "assets" / "sample.json"
START, END = "2025-07-01", "2029-12-31"


def simulate(model, seed=7):
    """One row per day: the price, and the forecast made that evening for the next day."""
    rng = np.random.default_rng(seed)
    price = peak = 3.20
    since_jump, jumped, rows = 0, 0, []
    for day in pd.date_range(START, END):
        today = pd.DataFrame([[since_jump, peak - price, jumped, (day.dayofweek + 1) % 7, HOME]],
                             columns=FEATURES)
        chance = model.predict_proba(today)[0, 1]
        # Made-up moves: jumps head back toward about $3.25, and quiet days slip.
        jump = max(JUMP + 0.005, rng.normal(0.7 * (3.25 - price), 0.03))
        slip = min(0.03, rng.normal(-0.017, 0.009))
        rows.append((f"{day:%Y-%m-%d}", round(price, 3), round(chance, 3),
                     round(price - 0.03, 2), round(price + (max(jump, 0.1) if chance > 0.1 else 0.01), 2)))
        jumped = int(rng.random() < chance)
        price += jump if jumped else slip
        peak = price if jumped else max(peak, price)
        since_jump = 0 if jumped else since_jump + 1
    return rows


def main():
    panel = load_panel()
    model = fit_model(panel, panel.index.max())
    cutoff = break_even_cutoff(training_rows(columbus_only(panel), TEST_START))
    rows = simulate(model)
    FILE.write_text(json.dumps({"cutoff": round(cutoff, 3), "days": rows}, separators=(",", ":")) + "\n")
    prices = pd.Series([row[1] for row in rows])
    print(f"Wrote {len(rows)} simulated days, ${prices.min():.2f} to ${prices.max():.2f}, "
          f"{(prices.diff().round(3) >= JUMP).mean():.0%} with a jump")


if __name__ == "__main__":
    main()
