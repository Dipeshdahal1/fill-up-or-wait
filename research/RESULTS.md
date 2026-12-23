# Training on 43 cities beats the weekday rule

Run `python -m research.pooled_test`. The model trains on Columbus plus 42 other Midwest cities with
the same price cycle, and it knows whether prices jumped today.

## Accuracy, September 10, 2025 to December 21, 2026 (291 days, 46 jumps)
| Forecast | Brier (lower is better) | AUC (higher is better) |
|---|---|---|
| Weekday rate | 0.1248 | 0.696 |
| Current model | 0.1255 | 0.706 |
| **43-city model** | **0.1033** | **0.814** |

- Brier is 17% lower than the weekday rate. Gap: -0.0215 (95% range -0.0314 to -0.0131).
- On days with no jump yet that day, the gap is -0.0081 (-0.0143 to -0.0023), so it also helps with first jumps.
- At the 11% cutoff it caught 39 of 46 jumps with 136 warnings. The current model caught 38 with 157.
- Leakage check: deleting all later data left the sampled forecasts unchanged.

## Money, same simulated driver as the README
- 43-city model: 0.85 cents a gallon saved (95% range -0.92 to 2.80). Current model: 0.36.
- Every Sunday: 2.17 cents (0.24 to 4.13), still the best simple rule in this test.

## Limits
- `PLAN.md` fixed the choice using data before September 10, 2025. The gap there was -0.0062
  (-0.0141 to 0.0018) on 118 days with 14 jumps.
- The test period had already been used to look at the current model. Forecasts logged from now on are the clean test.
