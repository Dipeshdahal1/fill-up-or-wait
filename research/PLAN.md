# Frozen plan (written before any candidate was scored)
Development days: 2025-01-15 to 2025-09-09 only. Held-out period (from 2025-09-10) is not read.
Candidates:
 A. current logistic + `jumped_today` flag
 B. A, trained on Columbus plus Midwest metros that cycle, shared slopes, city dummies, same L2 penalty
 C. 50/50 average of A and the weekday rate
City screen for B uses only prices before 2025-01-15: jump rate >= 8% and median daily change < 0.
Primary score: Brier difference from the weekday rate on the same Columbus days, 28-day block bootstrap.
If the range includes zero, keep the simpler model. Test at most one winner on the held-out period, once.

# Decision, written before reading the held-out period
B has the best development score (-0.0062, range -0.0141 to +0.0018), so B is the one candidate to run on the
held-out period, once, with no changes: same features, penalty, and the same 42 cities. The range includes zero,
so a good result is supportive, not proof. This period was already viewed for the current model.
