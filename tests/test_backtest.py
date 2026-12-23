import itertools

import numpy as np
import pandas as pd
import pytest

from src.backtest import hindsight_fills, lag_prices, simulate

NEVER = np.zeros(7, dtype=bool)
PRICE = np.array([3.0, 2.0, 4.0, 1.0, 5.0, 3.0, 2.0])


def test_fill_when_empty_by_hand():
    # 3-day tank: buy 3 gallons on day 3 at $1 and 3 on day 6 at $2.
    paid = simulate(PRICE, NEVER, tank_days=3, start=0)
    assert paid[1:].tolist() == [1, 1, 1, 2, 2, 2]


def test_early_fill_buys_only_what_was_used():
    # Fill on day 1 (1 gallon at $2), empty on day 4 (3 at $5), then the
    # final top-up on day 6 (2 at $2).
    wants = NEVER.copy()
    wants[1] = True
    paid = simulate(PRICE, wants, tank_days=3, start=0)
    assert paid[1:].tolist() == [2, 5, 5, 5, 2, 2]
    assert paid[1:].sum() == 21


def test_cannot_buy_on_a_day_with_no_price():
    price = PRICE.copy()
    price[3] = np.nan
    wants = NEVER.copy()
    wants[3] = True
    paid = simulate(price, wants, tank_days=3, start=0)
    # Empty on day 3, so all 4 gallons are bought on day 4 at $5.
    assert paid[1:].tolist() == [5, 5, 5, 5, 2, 2]


def test_lagged_driver_pays_the_next_days_figure():
    days = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-08"])
    pump = lag_prices(pd.Series([3.0, 3.2, 3.1], index=days))
    assert pump["2026-01-05"] == 3.2
    assert pump["2026-01-07"] == 3.1
    assert pd.Timestamp("2026-01-06") not in pump.index  # Jan 7 figure is missing


def test_hindsight_matches_checking_every_possible_plan():
    price = np.array([3.0, 2.0, 4.0, np.nan, 5.0, 3.0, 2.5, 2.9, 3.1])
    plans = itertools.product([False, True], repeat=len(price))
    cheapest = min(simulate(price, plan, 3, 0)[1:].sum() for plan in plans)
    best = simulate(price, hindsight_fills(price, 3, 0), 3, 0)
    assert best[1:].sum() == pytest.approx(cheapest)
