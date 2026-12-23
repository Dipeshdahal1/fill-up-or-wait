# Data sources (collected 2026-12-23)

"Known at forecast time" assumes a forecast made in the evening of day t for day t+1.

## Downloaded

### AAA metro and state averages, via lykmapipo/US-Gas-Prices
- URL: https://github.com/lykmapipo/US-Gas-Prices (commit 851d68be64f5339423719df23cd464bf83a3d17d). Built by `scripts/build_metros.py`.
- Files: `aaa_metro_regular_midwest.csv`, `aaa_metro_regular_all_us.csv`, `aaa_state_regular_all_us.csv`, `aaa_collection_times.csv`; coverage in `coverage_*.csv`.
- Daily with gaps. Metros: 629 days, 2023-12-27 to 2026-12-22, 521 back-to-back pairs, and the same gaps in every metro (Alexander County, IL is shorter). States: 820 days, 2023-12-24 to 2026-12-22, 805 pairs.
- Dropped: five Alexander County rows priced 0.0, and one state file with a different column layout. The Columbus series equals the project's file on all 629 days.
- Delay: first commit is a median of about 21 hours after 00:00 UTC of the date label (late afternoon Eastern). Day t is usable that evening, not that morning. All metros arrive together. Maximum was about 34 hours.
- The repo holds no wholesale or crude data.
- Terms: the repo is MIT, but the scraper's author does not own AAA's prices, so MIT does not settle reuse of the numbers.
- AAA terms: gasprices.aaa.com could not be opened from here, so ITS OWN TERMS WERE NOT READ. The terms of AAA Club Alliance (which operates AAA Ohio Auto Club) were read at https://cluballiance.aaa.com/about/terms-of-use . They limit content to "personal, non-commercial use" and bar automated access and redistribution without written approval. They do not mention gasprices.aaa.com, and whether they cover it is unclear. Keep the data out of any public repo or app until AAA answers.

### WTI crude, Cushing spot, via datasets/oil-prices
- `wti_spot_daily.csv`: 758 trading days, 2023-12-01 to 2026-12-15, USD per barrel. Third-party mirror of EIA series RWTC; not compared with EIA directly.
- URL: https://github.com/datasets/oil-prices (`data/wti-daily.csv`). EIA page: https://www.eia.gov/dnav/pet/hist/RWTCD.htm
- Delay: the file refreshed 2026-12-23 still ended 2026-12-15. EIA spot prices are released weekly, so treat a value as unknown for up to about 8 days. Joining on the trade date would leak. The file is also the latest revision, not what was visible then.
- Terms: README cites EIA's public-domain policy, with acknowledgment requested; packaging is PDDL; the LICENSE file is a public-domain dedication.

## Found but not downloaded (shell blocked; WebFetch returns summaries, not files)

| Series | ID / URL | Frequency and delay | How to get it |
|---|---|---|---|
| NY Harbor conventional regular gasoline spot | FRED DGASNYH, https://fred.stlouisfed.org/series/DGASNYH ; 1986-06-02 to 2026-12-15 when read | Daily values, weekly release (updated Wed 2026-12-16, next 12-23) | "Download" button on the page (CSV), no key; or allow the host for the shell |
| All EIA daily spot prices (NYH, Gulf Coast, Los Angeles RBOB) | https://www.eia.gov/dnav/pet/pet_pri_spt_s1_d.htm | Same weekly release | Series history on the page; or EIA API with a free key |
| WTI on FRED | DCOILWTICO (ID not opened here) | As above | As above |
| Midwest (PADD 2) weekly retail regular | FRED GASREGMWW, https://fred.stlouisfed.org/series/GASREGMWW ; 1992-05-11 onward | Priced 8 a.m. Monday. EIA's notes say about 5 p.m. Monday, but recent releases seen were Tuesday. Use from Tuesday evening | As above |
| Ohio and Cleveland weekly retail | Area selector at https://www.eia.gov/dnav/pet/pet_pri_gnd_dcus_r20_w.htm . Series IDs NOT verified | As above | As above |
| Prior-day wholesale prices | https://www.eia.gov/todayinenergy/prices.php | Weekday mornings, prior close: the only next-morning free source found. Futures showed NA in the copy read | Would have to be collected daily from now on. Republished by permission from Refinitiv, CME and others, so check reuse |

EIA reuse policy: https://www.eia.gov/about/copyrights_reuse.php (public domain, cite with date; third-party material excepted). FRED pages also show a "copyrighted" banner while tagging these series public domain, citation requested.

## Not found free
- Chicago and Group 3 spot gasoline: not in EIA's current daily table. Search results pointed to paid services (OPIS, Argus, Platts).
- NYMEX RBOB futures history: no official free download found. CME licensing was not read.

## Lead-lag check
`scripts/leadlag.py` drops everything from 2025-09-10 onward on load. Output: `leadlag_counts_pre_2025-09-10.csv`.
- `jumps_t_cbus_not_yet` / `lead_then_cbus`: metro jumped on t and Columbus did not; then Columbus jumped on t+1.
- `weekday_expected`: Columbus jumps expected on those days from weekday rates alone (rates from the same sample).
- `same_day_both` uses all 230 pairs; the other columns use the 195 days with t-1, t and t+1 all present.
