"""Would following the advice have saved a weekly driver money?

The driver burns one gallon a day and a full tank lasts 7 days. Each day they
fill up or wait, and they must fill up once the tank is empty. A fill buys only
the gallons used since the last one, so every strategy buys the same total.

AAA publishes its average early in the morning, so the figure dated today
mostly describes yesterday's pumps. We therefore run the test twice:
  optimistic: the driver pays the figure dated today
  lagged:     the driver decides with today's figure but pays tomorrow's
The lagged version is the one to believe.

Run after src.model with `python3 -m src.backtest`. Adds to results/summary.json.
"""
import json

import numpy as np
import pandas as pd

from src.data import load_panel, load_prices
from src.model import (ONE_DAY, RESULTS, TEST_START, block_bootstrap, break_even_cutoff,
                       columbus_only, training_rows, walk_forward)

TANK_DAYS = 7
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def lag_prices(prices):
    """What the driver pays on day t if the figure dated t + 1 describes day t."""
    return pd.Series(prices.to_numpy(), index=prices.index - ONE_DAY)


def simulate(price, wants_to_fill, tank_days, start):
    """Price paid for the gallon burned on each day, starting full on day `start`.

    `price` covers every calendar day, with NaN where it is unknown. Nobody can
    buy on those days, so a driver who runs out then buys on the next known day.
    Everyone tops up on the last day, so no one gains by ending on empty.
    """
    paid = np.full(len(price), np.nan)
    last_fill = start
    for today in range(start + 1, len(price)):
        if np.isnan(price[today]):
            continue
        empty = today - last_fill >= tank_days
        if wants_to_fill[today] or empty or today == len(price) - 1:
            paid[last_fill + 1 : today + 1] = price[today]
            last_fill = today
    return paid


def hindsight_fills(price, tank_days, start):
    """Cheapest possible fill days for someone who knows every future price.

    Works backwards: the best plan after a fill on day i is the cheapest
    combination of the next fill day j and the best plan after j.
    """
    n = len(price)
    cost, next_fill = np.zeros(n), np.zeros(n, dtype=int)
    for i in range(n - 2, start - 1, -1):
        cost[i] = np.inf
        for j in range(i + 1, n):
            if np.isnan(price[j]):
                continue
            total = (j - i) * price[j] + cost[j]
            if total < cost[i]:
                cost[i], next_fill[i] = total, j
            if j - i >= tank_days:  # empty, so they cannot wait any longer
                break
    fills = np.zeros(n, dtype=bool)
    day = start
    while day < n - 1:
        day = next_fill[day]
        fills[day] = True
    return fills


def daily_paid(pump, advice, tank_days=TANK_DAYS):
    """For each strategy, the price paid per gallon on each day of driving.

    `pump` is the price the driver pays by date. `advice` maps a strategy name
    to a True/False Series of days it says to fill. Each strategy is averaged
    over `tank_days` different starting days.
    """
    days = pd.date_range(pump.index[0], pump.index[-1])
    price = pump.reindex(days).to_numpy()

    rules = {"Fill when empty": np.zeros(len(days), dtype=bool)}
    for name, says_fill in advice.items():
        # No figure that morning means no advice, so the driver waits.
        rules[name] = says_fill.reindex(days, fill_value=False).to_numpy()
    for number, weekday in enumerate(WEEKDAYS):
        rules[f"Every {weekday}"] = days.day_of_week == number

    runs = {name: [] for name in [*rules, "Perfect hindsight"]}
    for start in range(tank_days):
        for name, rule in rules.items():
            runs[name].append(simulate(price, rule, tank_days, start))
        best = hindsight_fills(price, tank_days, start)
        runs["Perfect hindsight"].append(simulate(price, best, tank_days, start))
    # Drop the first days, which not every start covers.
    return {name: np.mean(paid, axis=0)[tank_days:] for name, paid in runs.items()}


def results_table(paid):
    """Dollars per gallon and cents saved, with a 95% block bootstrap range."""
    rows = []
    for name, daily in paid.items():
        saved = block_bootstrap(100 * (paid["Fill when empty"] - daily))
        rows.append({"strategy": name, "dollars_per_gallon": daily.mean(),
                     "cents_saved_vs_empty": saved["mean"],
                     "low": saved["low"], "high": saved["high"]})
    return rows


def best_weekday(pump):
    """The fixed weekday with the lowest average price."""
    paid = daily_paid(pump, {})
    return min((f"Every {day}" for day in WEEKDAYS), key=lambda name: paid[name].mean())


def main():
    prices = load_prices()
    panel = load_panel()
    train = training_rows(columbus_only(panel), TEST_START)
    cutoff = break_even_cutoff(train)  # uses training days only
    predictions = walk_forward(panel)
    advice = {"Model advice": predictions["model"] >= cutoff,
              "Weekday-rate advice": predictions["weekday"] >= cutoff}

    summary = json.loads((RESULTS / "summary.json").read_text())
    summary["backtest_details"] = {"tank_days": TANK_DAYS}
    for key, pump in [("backtest", prices), ("backtest_lagged", lag_prices(prices))]:
        test = pump[pump.index >= TEST_START]
        paid = daily_paid(test, advice)
        summary[key] = results_table(paid)

        # The weekday someone would have picked using only pre-test prices.
        before = pump[(pump.index >= train.index[0]) & (pump.index < TEST_START - ONE_DAY)]
        weekday = best_weekday(before)
        summary["backtest_details"][key] = {
            "days_simulated": len(paid["Model advice"]),
            "days_with_price": len(test),
            "best_weekday_before_test": weekday,
            "model_cents_saved_vs": {
                other: block_bootstrap(100 * (paid[other] - paid["Model advice"]))
                for other in ["Weekday-rate advice", weekday]},
            "model_cents_saved_vs_empty_by_tank_days": {
                tank: results_table(daily_paid(test, advice, tank))[1]["cents_saved_vs_empty"]
                for tank in [7, 10, 14]},
        }
        print(f"\n{key}\n{pd.DataFrame(summary[key]).round(3).to_string(index=False)}")
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary["backtest_details"], indent=2))


if __name__ == "__main__":
    main()
