# Progress

Last updated: 2026-12-23. Update this after every finished step (rules in `CLAUDE.md`).

## Done
- Claude built a first version of all eight milestones in one go. We have not walked
  through any of them together yet.
- Rechecked on 2026-12-23: all 12 tests pass. The row, pair, rise, fall, jump and weekday
  counts in `CLAUDE.md` match `data/columbus_gas.csv`. The episode figures were not rechecked.
- Added the saving, progress and commit rules to `CLAUDE.md`, and started this file.
- Set up git on branch `main` and made the first commit (73722bf, 26 files). It is only on
  Dipesh's computer, not on GitHub.
- Design: C4 on the canvas "Fill up or wait: UI directions", with copies in `design/`.
- Research beyond Ohio (`research/`): real prices for 135 metros, a study review, and a new model
  trained on 43 cities. It beats the weekday rate: Brier 0.1033 vs 0.1248 (`research/RESULTS.md`).

## Next
1. Dipesh decides: switch the app to the 43-city model?
2. Build and test the 7-day forecast. The mockup's numbers after today are placeholders.
3. Build the C4 design as the real app.
4. Fresh review, then walk through the milestones together, starting with Setup.
5. Check AAA's terms before making the GitHub repository public.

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
- Demo design: dark and angular, with three tabs marked by thin lines at the top. Today shows only
  the price, dial, call and day card. Calendar holds the 7 days and the month. The third is How it works.
- Colors: orange is the risk of a jump, green is the FILL UP action, blue is calm or WAIT.
- Keep people coming back with a satisfying, useful app, not fake urgency.
- Describe results positively and accurately. Small savings are the point of the app.
- An early warning of only hours still counts. Dipesh wants to use it if we can find one.
- Dipesh wants the calendar of past prices public, which depends on AAA's terms.
- Dipesh runs the git commands himself, because Claude's file tools can't write to `.git`.
- The model is not tuned against the test period, even though it does not beat the
  weekday baseline (Brier 0.1255 vs 0.1248).
- Files that hold or show AAA prices stay out of git (`.gitignore` lists them) until the terms are checked.
- GitHub commits get short titles that say what changed.

## Open questions
- Do AAA's terms allow publishing the prices? We could not open the terms for gasprices.aaa.com.
  A regional AAA club's terms limit content to personal, non-commercial use (`research/SOURCES.md`).
