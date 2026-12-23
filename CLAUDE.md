# Fill Up or Wait? Columbus gas price predictor

## What we're building
A small Python project that answers one question for drivers in Columbus, Ohio:
**should I fill up today, or wait?**

It estimates the chance that the average price of regular jumps by 5 cents or more
tomorrow, turns that into a recommendation, and tests whether following the advice
would have saved money.

## Who I am and how we work
I'm Dipesh, a third-year applied math student at Ohio State. This is my first real
GitHub project, and I want to be proud of it and able to explain it in an interview.

We build this together, every step:
- Work on one milestone at a time. Say the plan in a few sentences before coding.
- When there's a real choice (which model, which cutoff, which chart), give me two or
  three options with the tradeoff and let me decide.
- After each piece, explain what it does and the math behind it in plain language.
  Then ask me one question to check that I've got it.
- Keep the code short and readable. No extra frameworks or features I didn't ask for.
- If a result looks too good, or the model doesn't beat the baseline, tell me.
- Ask me before every commit, and use clear commit messages.

## Saving work and tracking progress
These rules apply to every chat and every agent working on this project.
- At the start of a chat, read `PROGRESS.md` to see where we left off.
- Save all work directly in this project folder, including unfinished files and
  anything other agents make. Don't leave work only in a chat or a temporary folder.
- After each finished step, update `PROGRESS.md` with what's done, what's next and any
  decisions we made. Then ask me to approve a commit, and wait for my yes.

## The data
`data/midwest_gas.csv` has the other cities. `data/columbus_gas.csv` has two columns: `date`, `regular_usd_per_gallon`.
- 629 daily averages for the Columbus metro area, 2023-12-27 to 2026-12-22.
- Mostly continuous from September 2024, with gaps. The longest gap after that is
  23 days. Only compare rows that are exactly one day apart.
- The prices are AAA's. They were collected by github.com/lykmapipo/US-Gas-Prices,
  which publishes only the latest day. Older days are in that repo's git history,
  under `data/metro-daily-averages/YYYY-MM-DD.csv` (Ohio, Columbus).
- Check AAA's terms before publishing. Until then, keep `data/` in `.gitignore`
  and credit both sources in the README.

## What we already know (recheck these first)
From the 521 pairs of back-to-back days:
- Price fell on 386 days (average 2.4 cents) and rose on 132 (average 7.6 cents).
- 76 days had a jump of 5 cents or more, about 15 percent.
- Those jumps by weekday: Tue 20, Wed 23, Thu 17, Fri 12, Sat 4, Sun 0, Mon 0.
- Grouping jumps within 3 days of each other gives 43 episodes, with a median of
  14 days between starts. The range is 4 to 66 days, and data gaps stretch some.
- This matches a known pattern called Edgeworth price cycles: a sharp rise, then a
  slow decline as stations undercut each other. FTC economists documented it in
  Midwest cities, including in Ohio (Zimmerman, Yun and Taylor, working paper 303).

## Where the project stands (2026-12-23)
A first version of all eight milestones was built by Claude in one go, before we
walked through it together. It is committed locally but not published. Next, take me
through it one milestone at a time, explain the math, and ask me a check question.

Main result: the model trained on 43 Midwest cities beats the weekday baseline (Brier
0.1033 vs 0.1248). Its savings, 0.8 cents a gallon, are promising but the range still
includes zero. Do not tune the model against the test period to improve this.
The first version, Columbus only, tied the baseline (0.1255). See `research/RESULTS.md`.

Newest forecast: `python -m src.predict`. Full run order: `python -m src.fetch_data`, `src.model`, `src.backtest`, `src.charts`.

## Milestones
1. **Setup.** Repo, virtual environment, `.gitignore`, load the data, recheck the
   numbers above.
2. **See the cycle.** One clear chart of price over time with the jumps marked.
3. **Baselines.** Always say 15 percent, and use the weekday rate alone. The model
   has to beat both.
4. **Model.** Logistic regression for P(jump of 5+ cents tomorrow). Start with days
   since the last jump, how far the price has fallen since its last peak, and
   tomorrow's weekday.
5. **Honest test.** Train on earlier dates and test on later ones, never a random
   split. Report the Brier score, a calibration chart, and precision and recall.
6. **Does it save money?** Simulate a driver who needs gas about once a week.
   Compare our advice with filling up on a fixed day and with a perfect-hindsight
   driver. Report cents per gallon saved, with a bootstrap range.
7. **Demo.** A plain HTML, CSS and JavaScript page (`index.html`) showing the saved
   answer. We chose this over Streamlit so it could look like a designed page.
8. **README.** The question, the answer in one sentence, the best chart, how it
   works, where it fails, and how to run it.

## Watch out for
- **Leakage.** Every feature for a day must use only prices known by that day.
- **Few events.** 76 Columbus jumps is a small sample, so the model also learns from 42
  other cities. Those cities jump together, so stick to a handful of features.
- **Unusual year.** daily price changes in 2026 were about 1.5 times as spread out as in 2025. Check both periods.
- **Date labels.** The AAA average may lag what stations show by up to a day.
- **City average only.** We can't say which station is cheapest, and the README
  should say so.

## Not in version 1
Individual stations, in-store deals, alerts and a phone app. Those need a live price
source and can come later.
