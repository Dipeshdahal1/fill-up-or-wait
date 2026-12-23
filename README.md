# Fill up or wait?

<p align="center">
  <img src="assets/demo.gif" alt="The demo page calling fill up, with the chance of a price jump" width="640">
</p>

<h3 align="center">Columbus gas prices, predicted a day ahead.</h3>

Gas here **shoots up fast and slides down slowly**. This model reads that pattern and makes a call for the next day: fill up or wait.

```bash
python -m src.predict
```

That downloads the newest prices, forecasts the next day, and writes the guess to [`results/forecast_log.csv`](results/forecast_log.csv) before the answer is known.

## How it works

```
                  ┌─ days since last jump ─┐
 daily prices ──► ├─ drop from the peak ───┼──► logistic regression ──► chance of a
                  └─ tomorrow's weekday ───┘                            5¢+ jump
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

- **A real forecast:** a percentage and a call, logged ahead of time.
- **Tested forward in time:** each test day is predicted using only earlier days.
- **No peeking:** a test checks that features stay the same when future data is removed.
- **Reproducible:** one script rebuilds the price file from its public source.

## How good is it?

Honest answer: a solid start, not a crystal ball. Tested on 291 days from September 2025 to December 22, 2026:

- It caught 38 of 46 jumps, but about 3 of every 4 warnings were false alarms.
- It ranked jump days above quiet days about 71% of the time (AUC 0.71).
- A weekday-only rule did just as well (Brier 0.1248 vs the model's 0.1255).
- Money saved: 0.4 cents a gallon (95% range -1.6 to 2.5), so not clearly any.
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
python -m src.charts             # redraw the figures
python -m pytest -q
python -m http.server            # demo at http://localhost:8000
```

**Built with** Python, pandas, scikit-learn, Matplotlib, pytest, HTML, CSS and JavaScript.

## Project structure

```
src/        fetch, features, model, backtest, charts, predict
tests/      checks, including for leakage
results/    test scores and the forecast log
assets/     charts, logo, animation
index.html  demo page
```

## Fine print

- One average for the whole city, not station prices. Not financial advice, just gas.
- Savings figures assume AAA's average trails the pumps by a day, which I have not checked against stations.
- The weekday and jump-size choices were made after looking at all the data, including the test period.
- 110 of the 461 days in the savings test have no price, so the simulated driver cannot buy then.

## Credits

Prices are AAA daily metro averages, collected by [lykmapipo/US-Gas-Prices](https://github.com/lykmapipo/US-Gas-Prices). Not affiliated with AAA. Built with help from Claude, Anthropic's AI model.
