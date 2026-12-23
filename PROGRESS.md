# Progress

Last updated: 2026-12-23. Update this after every finished step (rules in `CLAUDE.md`).

## Done
- Claude built a first version of all eight milestones in one go. We have not walked
  through any of them together yet.
- Rechecked on 2026-12-23: all 12 tests pass. The row, pair, rise, fall, jump and weekday
  counts in `CLAUDE.md` match `data/columbus_gas.csv`. The episode figures were not rechecked.
- Added the saving, progress and commit rules to `CLAUDE.md`, and started this file.
- Set up git on branch `main`, with four commits so far. The first push to a private GitHub
  repository failed on sign-in, so check whether it has gone through since.
- Design: explored on the canvas "Fill up or wait: UI directions", with pictures in `design/`.
- Research beyond Ohio (`research/`): real prices for 135 metros and a study review.
- The project now uses a model trained on 43 cities. It beats the weekday rate: Brier 0.1033 vs
  0.1248 (`research/RESULTS.md`). The forecast log keeps the old model's guesses too. 13 tests pass.
- 7-day forecast (`src/outlook.py`): jump chances beat the weekday rate on average at every step from 1
  to 7 days, clearly at 1, 3, 5 and 6. Price ranges aim for 80% and hold 71% to 74%, after a fix for
  ranges that were too narrow (scores in `results/outlook.json`).
- The real app: Today, Calendar (months, Beat the model game) and How it works (color choice).
  Checked by an automated run at four screen sizes. `run_demo.bat` opens it.
- Wide layout: from 900 px, the three screens become one scrolling web page. Phones are unchanged.
- Automatic updates: `auto_update_on.bat` adds a Windows task that runs at 8:17 PM and 10:47 PM and
  catches up if the PC was off. AAA's prices usually arrive around 7 PM. Not yet confirmed on Windows.
- Online demo: `src/sample.py` writes simulated prices to `assets/sample.json`. The app shows them,
  clearly labeled, wherever the real `assets/app.json` is missing, so the public site has no AAA prices.

## Next
1. Dipesh play tests the app and lists what to change.
2. Fresh review, then walk through the milestones together, starting with Setup.
3. Make the advice save more: try Sunday fill-ups plus jump warnings, chosen on data before 2025-09-10.
4. Make the repository public and turn on GitHub Pages, for the resume.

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
- This is a GitHub and resume project, not a public product. The website is a demo with simulated
  prices. Asking AAA for permission is on hold, and so are the app stores and a Chrome extension.
- Use the 43-city model (Dipesh, 2026-12-23).
- All work is saved in this folder, and Dipesh approves every commit.
- The demo is plain HTML, CSS and JavaScript, not Streamlit.
- Demo design: dark and angular, with three tabs marked by thin lines at the top. Today shows only
  the price, dial, call and day card. Calendar holds the month and the game. The third is How it works.
- Colors: orange (the default) is the risk of a jump, green is FILL UP, blue is calm or WAIT. People can
  change orange to pink, violet or yellow at the bottom of the third tab.
- The three lines at the top have no words under them.
- Calendar: solid red (jump), green (average) or grey (unknown) only, with no percentages and no 7-day
  strip. Coming days turn red at a 50%+ chance and stay grey below that.
- Personality: a gas drop rides the price line and hops when tapped. Movement is slow and small, and
  stops for people whose device asks for less motion.
- Beat the model: a daily yes or no guess on the Calendar tab. Scores stay in the browser.
- Keep people coming back with a satisfying, useful app, not fake urgency.
- Describe results positively and accurately. Small savings are the point of the app.
- An early warning of only hours still counts. Dipesh wants to use it if we can find one.
- Dipesh runs the git commands himself, because Claude's file tools can't write to `.git`.
- The model is never tuned against the test period. New ideas are chosen on data before 2025-09-10.
- Files that hold or show AAA prices stay out of git (`.gitignore` lists them) until the terms are checked.
- GitHub commits get short titles that say what changed.

## Open questions
- Showing real prices to the public would need AAA's permission (`research/SOURCES.md`).
