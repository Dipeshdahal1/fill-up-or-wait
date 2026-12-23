# Fill up or wait?

<p align="center">
  <img src="assets/demo.gif" alt="The app: today's call, the calendar and guessing game, and how it works" width="320">
</p>

<h3 align="center">Columbus gas prices, predicted a day ahead.</h3>

Gas here **shoots up fast and slides down slowly**. This model learns that pattern from 43 Midwest cities and makes a call for the next day: fill up or wait.

```bash
python -m src.predict
```

That downloads the newest prices, forecasts the next 7 days, updates the app, and writes tomorrow's guess to [`results/forecast_log.csv`](results/forecast_log.csv) before the answer is known.

## How it works

```
                  ┌─ days since last jump ─┐
 daily prices ──► ├─ drop from the peak ───┼──► logistic regression ──► chance of a
 in 43 cities     ├─ jumped today? ────────┤                            5¢+ jump
                  └─ tomorrow's weekday ───┘
                                                                            │
                                               above 11%: fill up   ◄───────┴───────►   below: wait
```

<p align="center">
  <img src="assets/price-cycle.png" alt="Columbus prices jump quickly and fall slowly" width="760">
</p>

<p align="center">
  <img src="assets/jumps-by-weekday.png" alt="Jumps by weekday" width="760">
</p>

## Key features

- **Learns from 43 cities:** Columbus alone has too few jumps to learn from.
- **7 days ahead:** thousands of simulated weeks give each day a chance of a jump and a likely price range.
- **Beat the model:** guess whether prices will jump and keep score against it.
- **A real forecast:** a percentage and a call, logged ahead of time.
- **Tested forward in time:** each test day is predicted using only earlier days.
- **No peeking:** a test checks that features stay the same when future data is removed.
- **Reproducible:** one script rebuilds the price file from its public source.

## How good is it?

It beats simply knowing the weekday. Tested on 291 days from September 2025 to December 22, 2026:

- Its error is 17% lower than a weekday-only rule (Brier 0.1033 vs 0.1248, where lower is better).
- It caught 39 of 46 jumps. About 7 in 10 warnings were false alarms.
- It ranked jump days above quiet days about 81% of the time (AUC 0.81).
- Money saved: about 0.8 cents a gallon for a weekly driver. The 95% range is -0.9 to 2.8, so this is promising but not settled, and drivers who fill up less often did not save in this test.
- Looking 2 to 7 days ahead, its jump chances had 1% to 4% less error than the weekday rule. The price ranges aim to hold the real price 80% of the time and held it 71% to 74%.
- In the same test, simply filling up on Sundays averaged 2.2 cents a gallon (0.2 to 4.1). Other assumptions change which day wins.

<p align="center">
  <img src="assets/savings.png" alt="Savings by strategy" width="760">
</p>

## Run it

Needs Python and git.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.predict            # newest forecast
python -m src.model              # test the model
python -m src.backtest           # test the savings
python -m src.outlook            # test the 7-day forecast
python -m src.charts             # redraw the figures
python -m pytest -q
python -m http.server            # the app, at http://localhost:8000
```

On Windows, double-click `run_demo.bat` to do the setup, run the tests and open the app. Then double-click `auto_update_on.bat` once, and the forecast refreshes itself every evening.

**Built with** Python, pandas, scikit-learn, Matplotlib, pytest, HTML, CSS and JavaScript.

## Project structure

```
src/        fetch, features, model, 7-day outlook, backtest, charts, predict
tests/      checks, including for leakage
research/   study notes, data sources, how the model was chosen
results/    test scores and the forecast log
assets/     charts, logo, font, animation
index.html  the app, with app.js and style.css
```

## Fine print

- One average for the whole city, not station prices. Not financial advice, just gas.
- Savings figures assume AAA's average trails the pumps by a day, which I have not checked against stations.
- The first version, trained on Columbus alone, was tested on the same period and only tied the weekday rule. The 43-city version was chosen on earlier data, then tested. Forecasts logged from now on are the cleanest test.
- The weekday and jump-size choices were made after looking at all the data, including the test period.
- 110 of the 461 days in the savings test have no price, so the simulated driver cannot buy then.

## Credits

Prices are AAA daily metro averages, collected by [lykmapipo/US-Gas-Prices](https://github.com/lykmapipo/US-Gas-Prices). Not affiliated with AAA. The font is [Space Grotesk](https://github.com/floriankarsten/space-grotesk), under the SIL Open Font License. Built with help from Claude, Anthropic's AI model.
