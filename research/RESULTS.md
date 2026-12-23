# Training on 43 cities beats the weekday rule

This is now the live model: run `python -m src.model`, then `python -m src.backtest`. It trains on Columbus plus 42 other Midwest cities with
the same price cycle, and it knows whether prices jumped today. "Old model" is the first version, trained on Columbus alone;
`python -m research.pooled_test` compares them.

## Accuracy, September 10, 2025 to December 21, 2026 (291 days, 46 jumps)
| Forecast | Brier (lower is better) | AUC (higher is better) |
|---|---|---|
| Weekday rate | 0.1248 | 0.696 |
| Old model | 0.1255 | 0.706 |
| **43-city model** | **0.1033** | **0.814** |

- Brier is 17% lower than the weekday rate. Gap: -0.0215 (95% range -0.0314 to -0.0131).
- On days with no jump yet that day, the gap is -0.0081 (-0.0143 to -0.0023), so it also helps with first jumps.
- At the 11% cutoff it caught 39 of 46 jumps with 136 warnings. The old model caught 38 with 157.
- Leakage check: deleting all later data left the sampled forecasts unchanged.

## Money, same simulated driver as the README
- 43-city model: 0.85 cents a gallon saved (95% range -0.92 to 2.80). Old model: 0.36.
- Every Sunday: 2.17 cents (0.24 to 4.13), still the best simple rule in this test.

## Limits
- Savings depend on the driver. With a 10-day tank the model lost 1.4 cents, and with 14 days it lost 0.4.
- They also depend on whether AAA's figure trails the pumps. If it does not, the estimate is 2.5 cents (0.5 to 4.7).
- `PLAN.md` fixed the choice using data before September 10, 2025. The gap there was -0.0062
  (-0.0141 to 0.0018) on 118 days with 14 jumps.
- The test period had already been used to look at the old model. Forecasts logged from now on are the clean test.
