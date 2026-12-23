"""Compare the live 43-city model with the first version, trained on Columbus alone.

Run from the project folder: python -m research.pooled_test
Cities, features and settings were fixed in PLAN.md before the test year was scored.
"""
import numpy as np
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import load_panel
from src.model import block_bootstrap, columbus_only, jump_chance, training_rows, walk_forward

OLD_FEATURES = ["days_since_jump", "drop_from_peak", "tomorrow_weekday"]


def make_old_model():
    return make_pipeline(make_column_transformer(
        (StandardScaler(), OLD_FEATURES[:2]),
        (OneHotEncoder(handle_unknown="ignore"), OLD_FEATURES[2:])), LogisticRegression())


def old_chance(columbus, day):
    train = training_rows(columbus, day)
    model = make_old_model().fit(train[OLD_FEATURES], train["jump_tomorrow"])
    return model.predict_proba(columbus.loc[[day]][OLD_FEATURES])[0, 1]


def main():
    panel = load_panel()
    columbus = columbus_only(panel)
    days = walk_forward(panel).dropna(subset=["actual"])
    days["old"] = [old_chance(columbus, day) for day in days.index]

    # Leakage check: deleting everything after a day must not change its forecast.
    for day in days.index[::40]:
        assert np.isclose(days.loc[day, "model"], jump_chance(panel[panel.index <= day], day))
    print(f"{panel['city'].nunique()} cities, leakage check passed")

    after = columbus["jumped_today"].reindex(days.index) == 1
    for title, part in [("All days", days), ("No jump today", days[~after]), ("Jumped today", days[after])]:
        print(f"{title}: {len(part)} days, {int(part['actual'].sum())} jumps")
        weekday_error = (part["weekday"] - part["actual"]) ** 2
        for name in ["weekday", "old", "model"]:
            gap = block_bootstrap((part[name] - part["actual"]) ** 2 - weekday_error)
            print(f"  {name:8s} Brier {brier_score_loss(part['actual'], part[name]):.4f}"
                  f"  AUC {roc_auc_score(part['actual'], part[name]):.3f}"
                  f"  vs weekday {gap['mean']:+.4f} ({gap['low']:+.4f} to {gap['high']:+.4f})")


if __name__ == "__main__":
    main()
