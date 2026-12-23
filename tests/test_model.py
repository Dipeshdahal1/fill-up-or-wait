import numpy as np
import pandas as pd
import pytest

from src.data import build_features
from src.model import (TRAIN_START, block_bootstrap, break_even_cutoff, jump_chance,
                       training_rows, walk_forward)


def fake_prices(n=120):
    """A repeating cycle: one 20-cent jump, then ten small drops.

    Starts 11 days early so that, as in the real data, TRAIN_START is a jump day.
    """
    steps = np.where(np.arange(n) % 11 == 0, 0.20, -0.02)
    first_day = TRAIN_START - pd.Timedelta(days=11)
    return pd.Series(3 + steps.cumsum(), index=pd.date_range(first_day, periods=n))


def test_training_outcomes_were_known_before_the_prediction_day():
    features = build_features(fake_prices())
    day = features.index[60]
    train = training_rows(features, day)
    outcome_dates = train.index + pd.Timedelta(days=1)
    assert outcome_dates.max() == day - pd.Timedelta(days=1)


def test_predictions_ignore_later_prices():
    prices = fake_prices()
    day = prices.index[80]
    changed = prices.copy()
    later = changed.index > day
    changed[later] += np.random.default_rng(0).normal(0, 1, later.sum())

    columns = ["model", "weekday", "constant"]
    start = prices.index[70]
    before = walk_forward(build_features(prices), start).loc[:day, columns]
    after = walk_forward(build_features(changed), start).loc[:day, columns]
    pd.testing.assert_frame_equal(before, after)


def test_forecast_uses_other_cities_only_from_the_past():
    home, other = fake_prices(), fake_prices()
    day = home.index[80]
    changed = other.copy()
    changed[changed.index > day] += 1
    chances = [jump_chance(pd.concat([build_features(home), build_features(p, "Dayton-OH")]), day)
               for p in (other, changed)]
    assert chances[0] == chances[1]


def test_break_even_cutoff():
    # A jump costs 9 cents and a quiet day saves 1, so break-even is 1 / (9 + 1).
    train = pd.DataFrame({"jump_tomorrow": [1, 0, 0], "change_tomorrow": [0.09, -0.02, 0.0]})
    assert break_even_cutoff(train) == pytest.approx(0.1)


def test_bootstrap_of_a_constant_has_no_spread():
    result = block_bootstrap(np.full(50, 2.0), block=7, repeats=100)
    assert result == {"mean": 2.0, "low": 2.0, "high": 2.0}
