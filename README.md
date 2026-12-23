# Fill up or wait?

<p align="center">
  <img src="assets/demo.gif" alt="The app on a phone: today's call, the calendar and guessing game, and how it works" width="300">
</p>

**Gas in Columbus shoots up overnight, then takes two weeks to slide back down.** This app tells you whether to fill up today or wait a day. No station hunting, no coupons, just one call backed by a model trained on 43 cities.

**[Try the live demo](https://dipeshdahal1.github.io/fill-up-or-wait/)** (it runs on simulated prices; [here's why](#fine-print))

## How it works

```
                  ┌─ days since last jump ─┐
 daily prices ──► ├─ drop from the peak ───┼──► logistic regression ──► chance of a 5¢+ jump
 in 43 cities     ├─ jumped today? ────────┤                                     │
                  └─ tomorrow's weekday ───┘                     11% or more ─────┴───── below 11%
                                                                      │                      │
                                                                   FILL UP                 WAIT
```

1. **Collect.** One command rebuilds the daily price history for the whole Midwest from its public source.
2. **Learn.** Columbus alone has only 76 jumps, so the model also learns from 42 other cities with the same cycle.
3. **Decide.** One jump costs more than a day of waiting saves, so it's worth filling up at just an 11% chance.
4. **Look ahead.** Thousands of simulated weeks turn the one-day model into a 7-day outlook.
5. **Keep score.** Each next-day forecast is logged before the answer is known, in [`results/forecast_log.csv`](results/forecast_log.csv).

<p align="center">
  <img src="assets/web.png" alt="The full-page version on a computer, with simulated prices" width="820">
</p>

## Key features

- **One clear call:** FILL UP or WAIT, with the chance of a jump on a dial.
- **Beat the model:** guess whether prices will jump, and keep score against it.
- **Phone and computer layouts:** three swipeable screens, or one full page.
- **Updates itself:** a scheduled task refreshes the forecast every evening.
- **Tested forward in time:** each test day is predicted using only earlier days.
- **No peeking:** automated tests check that future prices never change a forecast.
- **No frameworks in the app:** plain HTML, CSS and JavaScript, with motion that respects reduced-motion settings.

## Results

Tested on 291 days, from September 2025 to December 2026:

| Forecast | Error (Brier, lower is better) | Ranking (AUC, higher is better) |
|---|---|---|
| Weekday rule | 0.1248 | 0.70 |
| First version, Columbus only | 0.1255 | 0.71 |
| **43-city model** | **0.1033** | **0.81** |

- **17% less error** than knowing the weekday, with a 95% range that stays clear of zero.
- **39 of 46 jumps caught.** The cost is caution: about 7 in 10 warnings were false alarms.
- **About 0.8¢ a gallon saved** for a weekly driver. The range is -0.9¢ to 2.8¢, so it's promising, not proven.
- **The rule to beat:** filling up every Sunday saved 2.2¢ in the same test. Combining the two is next.

<p align="center">
  <img src="assets/savings.png" alt="Cents saved per gallon by each strategy" width="700">
</p>

How the model was chosen, and what didn't work, is in [`research/`](research/RESULTS.md).

## Stack

| What | How |
|---|---|
| Model | Python, scikit-learn, pandas, NumPy |
| Data | Daily averages for 135 Midwest metros, rebuilt from git history |
| Testing | pytest, walk-forward backtest, block bootstrap |
| Charts | Matplotlib |
| App | HTML, CSS, JavaScript, SVG |

## Running locally

Needs Python and git.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.predict            # newest prices and forecast
python -m http.server            # open http://localhost:8000
```

On Windows, double-click `run_demo.bat`, then `auto_update_on.bat` once for evening updates.

To repeat the tests:

```bash
python -m src.model              # accuracy
python -m src.backtest           # savings
python -m src.outlook            # 7-day outlook
python -m src.charts             # figures
python -m pytest -q
```

## Project structure

```
fill-up-or-wait/
├── index.html, app.js, style.css    the app
├── src/
│   ├── fetch_data.py                rebuild the price history
│   ├── data.py                      features, one row per city and day
│   ├── model.py                     train and test the model
│   ├── outlook.py                   simulate the next 7 days
│   ├── backtest.py                  does it save money?
│   ├── predict.py                   daily forecast and log
│   ├── sample.py                    simulated prices for the demo
│   └── charts.py                    README figures
├── tests/                           including leakage checks
├── research/                        studies, sources, model choice
└── results/                         scores and the forecast log
```

## Fine print

- The live demo and the pictures of the app use simulated prices, because AAA's prices aren't mine to publish. All results come from real prices, which `python -m src.fetch_data` downloads.
- It forecasts one average for the city, not station prices.
- The savings test assumes AAA's average trails the pumps by a day, which I haven't checked against stations. Drivers who fill up every 10 to 14 days did not save.
- The first version was tested on the same period, and the jump size was picked after seeing all the data. Forecasts logged from now on are the cleanest test.

## Credits

- Prices: AAA daily metro averages, collected by [lykmapipo/US-Gas-Prices](https://github.com/lykmapipo/US-Gas-Prices). Not affiliated with AAA.
- Price cycles: research by [FTC economists](https://www.ftc.gov/sites/default/files/documents/reports/edgeworth-price-cycles-gasoline-evidence-u.s./wp303_0.pdf) on Midwest cities.
- Font: [Space Grotesk](https://github.com/floriankarsten/space-grotesk), SIL Open Font License.
- Built with help from Claude, Anthropic's AI model.

## Author

[Dipesh Dahal](https://github.com/Dipeshdahal1), applied math at Ohio State.
