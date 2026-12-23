import pandas as pd

from src.data import build_features


def make(values, dates):
    return pd.Series(values, index=pd.to_datetime(dates), name="price")


def test_target_looks_one_day_ahead():
    f = build_features(make([3.00, 3.10, 3.08], ["2026-01-05", "2026-01-06", "2026-01-07"]))
    assert f["jump_tomorrow"].iloc[0] == 1
    assert f["jump_tomorrow"].iloc[1] == 0
    assert pd.isna(f["jump_tomorrow"].iloc[2])


def test_missing_day_has_no_target():
    f = build_features(make([3.00, 3.10], ["2026-01-05", "2026-01-07"]))
    assert pd.isna(f["jump_tomorrow"].iloc[0])


def test_features_do_not_change_when_the_future_is_removed():
    dates = pd.date_range("2026-01-01", periods=8)
    full = make([3.0, 3.1, 3.08, 3.05, 3.02, 3.2, 3.18, 3.15], dates)
    cols = ["days_since_jump", "drop_from_peak", "jumped_today", "tomorrow_weekday"]
    for n in range(2, 8):
        a = build_features(full)[cols].iloc[n - 1]
        b = build_features(full.iloc[:n])[cols].iloc[-1]
        pd.testing.assert_series_equal(a, b)
