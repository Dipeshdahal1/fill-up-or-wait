# Progress

Last updated: 2026-12-23. Update this after every finished step (rules in `CLAUDE.md`).

## Done
- Claude built a first version of all eight milestones in one go. We have not walked
  through any of them together yet.
- Rechecked on 2026-12-23: all 12 tests pass. The row, pair, rise, fall, jump and weekday
  counts in `CLAUDE.md` match `data/columbus_gas.csv`. The episode figures were not rechecked.
- Added the saving, progress and commit rules to `CLAUDE.md`, and started this file.

## Next
1. Dipesh runs the git commands from chat to create the repository and first commit
   (approved 2026-12-23). Claude's file tools can't write to `.git`. Nothing is on GitHub.
2. Walk through milestone 1, Setup: explain the data loading and the math, then one
   check question. Continue one milestone at a time.
3. Check AAA's terms before pushing anything to GitHub.

## Walkthrough
- [ ] 1. Setup
- [ ] 2. See the cycle
- [ ] 3. Baselines
- [ ] 4. Model
- [ ] 5. Honest test
- [ ] 6. Does it save money?
- [ ] 7. Demo
- [ ] 8. README

## Decisions
- All work is saved in this folder, and Dipesh approves every commit.
- The demo is plain HTML, CSS and JavaScript, not Streamlit.
- The model is not tuned against the test period, even though it does not beat the
  weekday baseline (Brier 0.1255 vs 0.1248).
- `data/*.csv` stays out of git until AAA's terms are checked. The files listed under
  open questions are left uncommitted for the same reason.

## Open questions
- Do AAA's terms allow publishing the prices? These files also contain or show prices and
  `.gitignore` does not cover them, so do not use `git add .` until this is settled:
  `assets/demo.gif`, `assets/demo.json`, `assets/history.svg`, `assets/history-small.svg`,
  `assets/price-cycle.png`, `results/summary.json`. The README and demo page need some of them.
