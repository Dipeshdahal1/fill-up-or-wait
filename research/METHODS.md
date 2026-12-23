# Predicting retail gas price jumps: evidence and methods
Written 2026-12-23 for the Columbus forecast. No model was fitted and no price rows were analysed. Counts below come from CLAUDE.md, summary.json and arithmetic on them.

**How sources were read.** Pages were opened with a fetch tool that returns a model-written extraction, not raw text. Check any coefficient against the PDF before publishing it. Labels: [full text] = paper body opened, [abstract] = abstract only, [news] = press report, [own] = general statistical knowledge or my inference, with no source opened.

## 0. What the current numbers imply [own]
- 76 jumps in 521 pairs; 46 of them are in the 291 scored test days. So at most about 30 jumps in 230 pairs precede the 2025-09-10 test start. That is the real budget for choosing features on Columbus alone.
- 76 jump days form only 43 episodes. Many jump days are second or later days of one restoration. The target mixes two events: a restoration starting, and one continuing.
- Weekday Brier 0.12485 vs constant 0.13412: skill is only about 7%. Model minus weekday is +0.0007, 95% interval -0.0019 to +0.0032. Improvements below roughly 0.003 would be hard to detect here, and a model that differs more from the baseline would have a wider interval.
- `drop_from_peak` is already most of a margin measure. A wholesale margin adds only what wholesale did since the peak, plus peak-to-peak margin differences.

## 1. What predicts restorations
### Margin over wholesale: best direct evidence, but contested
- **Lewis & Noel, Speed of Gasoline Price Response (2010 draft)** [full text]. Daily OPIS retail and rack, 90 cities, Jan 2004 to Aug 2005; Columbus is a named cycling example. Two-state Markov switching logit. For undercutting-to-restoration: current rack +0.254 (SE 0.016), lagged retail -0.249 (SE 0.016). My conversion, assuming the variables are in cents: each cent of margin lost multiplies the odds by about 1.28 (e^0.25). The paper does not state level units explicitly. Rack and retail coefficients are nearly equal and opposite, so margin is a sensible single feature. It also controls 18 daily rack changes. Weekday and days since restoration were not tested. In-sample only. https://uwaterloo.ca/economics/sites/default/files/uploads/files/Noel10-2010.pdf
- **Byrne & de Roos, Learning to Coordinate** [full text], Perth. Opposite message: once Thursday became the focal day, the price-cost gap was irrelevant to jump timing. https://sites.duke.edu/collardwexler/files/2019/02/learning-to-coordinate-gasoline.pdf
- **ACCC** [web page]: attributes cycles to retailers' own pricing decisions, not wholesale moves. https://www.accc.gov.au/consumers/petrol-and-fuel/petrol-price-cycles-in-the-5-largest-cities
- Reading: margin probably helps where timing floats, and little where a weekday rule dominates. Columbus sits between (no Sunday or Monday jumps, but a 14-day median gap, so a weekday alone cannot say which week).

### Recent wholesale increases: small effect
- **Gonzalez & Hurtado (2019 draft)** [full text]. GasBuddy stations, 313 metros, Sep 2017 to Apr 2018. In cycling markets a crude increase on day t, t-1 or t-2 goes with a 3.4, 3.0 or 1.9 point higher chance that a station is at its trough. On the market's usual trough day the first two add a further 2.9 and 4.0 points. Appears to be a linear probability model; R2 about 0.10. https://facultystaff.richmond.edu/~churtado/Research/PricingStrategyHeterogeneity/PricingStrategyHeterogeneity.pdf

### Weekday: strong and repeated, but it shifts
- Same paper: Thursday is the modal peak in 59% of markets; more than 85% have modal troughs Monday to Wednesday; trough-to-trough gaps cluster at multiples of a week.
- St. Louis Fed (2016) [web page]: jumps often Thursday to Saturday. https://www.stlouisfed.org/on-the-economy/2016/may/why-gas-prices-cycle-midwest
- GasBuddy via AOL, Feb 2026 [news]: cheapest day Monday in Ohio and Indiana, Sunday in Michigan; dearest Thursday in all three. https://www.aol.com/articles/want-cheaper-gas-best-day-210912298.html
- Perth (Byrne & de Roos): Caltex's Thursday share of jumps went from 20% to 92% within six months of 2010. Weekday rules can change quickly, so they need monitoring.

### Time since last restoration
- No opened study gives a duration-dependence estimate. Lewis & Noel describe typical cycles of one to two weeks and marketwide restorations taking about two days. That supports a high chance right after a first jump, then a low one, then a rising one. The current model has a straight line in days since jump and cannot express that.

### Price leaders
- **Lewis 2012** [abstract only]: in each cycling Midwest city one chain raises all its stations to one level and most rivals match within 24 hours. https://ideas.repec.org/a/eee/indorg/v30y2012i4p342-351.html
- FTC WP303 [full text] reports that Lewis credits Speedway and QuikTrip with leadership.
- Inference: early station-level moves by the leader could be the best same-day signal. It is a nowcast, needs intraday station prices, and a next-day city average may miss it.

### Do cities move together?
- **Doyle, Muehlegger & Samphantharak, NBER 14162** [full text]: says jumps fall on the same dates across cities. The support seen was brief and descriptive; no lead-lag estimate. 115 metros, Apr 2000 to Mar 2001; 20 cycled, Toledo most strongly. It found rack changes unrelated to WHETHER a city cycles, and did not test timing. https://www.nber.org/papers/w14162.pdf
- No opened source measures whether one Ohio city leads another. If they move the same day, neighbours give no next-day warning, only cleaner estimates.

## 2. Published out-of-sample forecasts
- **Noel & Chu 2015, Energy Economics 51** [abstract only]: feasible forecasting rules in five Australian markets cut purchase cost by the equivalent of 11 to 15 US cents a gallon. Abstract gives no Brier, hit rate or RMSE. https://ideas.repec.org/a/eee/eneeco/v51y2015icp204-214.html
- **Holt, Igami & Scheidegger** [full text] is cycle DETECTION, not forecasting; its accuracy figures (up to 99% in Western Australia, 80% in Germany) must not be quoted as forecast accuracy. Useful here: simple detectors calibrate on tens of labelled station-quarters. https://arxiv.org/pdf/2111.03434v1
- I found no published out-of-sample Brier score for daily US restorations. That is absence in a short search, not proof none exists.
- Australian savings do not transfer: outside Perth and Adelaide 2025 cycles averaged 5 to 6.5 weeks, and ACCC says most stopped after late February 2026.

## 3. Cities to pool
FTC WP303 [full text]: daily OPIS, 350 cities, 1996 to 2007; 52 cities cycled for at least a year. https://www.ftc.gov/sites/default/files/documents/reports/edgeworth-price-cycles-gasoline-evidence-u.s./wp303_0.pdf
- Ohio: Akron, Canton, Cincinnati, Cleveland, Columbus, Dayton, Hamilton, Lima, Mansfield, Parkersburg-Marietta, Steubenville, Toledo.
- Indiana: Bloomington, Elkhart, Evansville, Fort Wayne, Gary, Indianapolis, Kokomo, Lafayette, Muncie, South Bend, Terre Haute.
- Michigan: Ann Arbor, Benton Harbor, Flint, Grand Rapids, Jackson, Kalamazoo, Lansing, Saginaw. Detroit only under a second test.
- Kentucky: Lexington, Louisville, Huntington-Ashland. Illinois: Chicago, Peoria, Rockford, Springfield, Champaign, Bloomington, Decatur.
- Also Minneapolis, Rochester and St. Cloud MN; Kansas City and St. Louis MO; Wichita KS.
- 2026 press reports name Michigan, Indiana, Ohio, Florida, Texas and parts of the West Coast.
- Recommendation: first pool Ohio + Indiana + Michigan; Louisville and Lexington next. Leave Florida and Texas out at first: different supply and possibly rhythm.
- The FTC list is old. Re-screen on pre-2025-09-10 data only: median daily change at or below -0.5 cents (the FTC rule), plus a similar jump rate and episode gap.

## 4. Methods for few events
- **van Smeden et al.** [full text, first part]: number of predictors, total sample and event fraction describe expected performance better than events per variable alone. Shrinkage beat plain maximum likelihood at 5 to 10 events per variable; ridge ranked best but shrank too far; backward elimination was worse and less stable; Firth miscalibrated average risk at low event fractions. https://pmc.ncbi.nlm.nih.gov/articles/PMC6710621
- Sensible [own]:
  - Discrete-time hazard = logistic regression on city-days with time-since-jump terms. Same tool already used, so easy to explain.
  - Two states: "jumped today" (continuation) and "not" (start).
  - Pool cities, with city intercepts shrunk to the group and shared slopes. City-specific slopes only if pooled data clearly support them.
  - Ridge penalty chosen in blocked time folds inside training.
  - Fixed 50/50 average of model and weekday probabilities. Do not learn weights.
- Would overfit [own]: boosting or neural nets, weekday x time interactions on Columbus alone, many wholesale lags, stepwise selection, trying many cut-offs, tuning on the test year.
- Pooling is not N times the data. Cities sharing jump dates and wholesale shocks are correlated; cluster uncertainty by date or week.

## 5. Seven-day outlook [own]
1. Fit the one-day hazard. Simulate 5,000 paths from today, one day at a time.
2. Each day: compute the chance from the simulated state and known weekday; draw jump or no jump; draw the price change from past training changes of that type; update days since jump, peak and margin.
3. Hold wholesale flat, or resample blocks of past wholesale changes. Never use later actual wholesale prices.
4. Report chance of a jump ON each day and chance of at least one BY each day, computed from paths. Show the 10th to 90th percentile price range.
5. Expect days 4 to 7 to drift toward weekday rates. Show that openly.

Scoring: Brier by horizon against a weekday-rate forecast; a calibration table with counts; pinball loss or CRPS and 80% coverage for prices, against no-change and a weekday-only simulation. Seven-day windows overlap, so bootstrap in blocks of 28 days or more.

## 6. Evaluation protocol
1. Freeze at most three candidates, features and penalty grid in writing first.
2. Choose using only data before 2025-09-10, with expanding-window folds across pooled cities. Standardise and tune inside each fold.
3. Primary score: Brier difference from weekday on identical Columbus days, block-bootstrapped. Secondary: log loss, calibration, starts-only and continuation-only scores.
4. Compare with a weekday baseline refitted on the same pooled data, so pooling is not mistaken for feature skill.
5. The test year has already been viewed for the first model. Run the one frozen winner on it once and call the result supportive, not final.
6. Real confirmation: log forecasts from 2026-12-23 onward before outcomes are known. At about 15% jumps, 100 days gives only about 15 jumps, so expect to wait most of a year.
7. Success rule: interval below zero. Otherwise keep the simpler model and say so.

Timing traps [own, verify]: use only wholesale quotes published before the forecast hour, not merely dated earlier. New York or Gulf futures and spot differ from the Midwest rack price Columbus stations pay. The AAA average may reflect the previous day's transactions, so same-day neighbour signals need a timestamp check.

## Gaps
- Not opened: full Lewis 2012 and Noel & Chu 2015 (paywalled); the CEPR article (blocked to the fetch tool); Canadian and German timing studies.
- No opened source quantified city lead-lag, time-since-jump effects, or weekday effects alongside margin.
