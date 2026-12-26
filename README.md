# Zippto Night Owl

**End the blanket fee waiver.** Night delivery lost ₹631,513 over eight weeks. Keep paid service in Bengaluru and review Mumbai after four weeks. In Gurugram and Hyderabad, test fewer stores only after confirming coverage and avoidable costs.

[Open the live Streamlit dashboard](https://zippto-night-owl-india.streamlit.app/) · [Read the report and CFO memo](https://github.com/d0nt0k/zippto-night-owl/blob/main/output/pdf/Night-Owl.pdf) · [See all 12 answers and SQL](ANSWERS.md)

| Since 28 September 2026 | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Gross basket | ₹475.08 | ₹575.30 |
| Contribution per order | -₹21.52 | ₹97.17 |
| Within promised time | 80.31% | 66.58% |
| Within ten minutes | 28.35% | 66.58% |
| Refunded share of GMV | 2.72% | 1.81% |

The experiment randomized the delivery fee. Free delivery raised night orders per assigned customer by **14.85%** (95% CI 10.09% to 19.83%) and cost **₹12.48** per assigned user in variable contribution. The increase in conversion was inconclusive. The experiment cannot establish what would happen if a store closed.

**Did people come back?** Among night buyers, 85.72% placed at least two orders. Across all assigned users, the waiver raised participation in both halves by 1.44 percentage points (95% CI 0.77 to 2.10). The final-week order gap was near zero. Comparing [individual slopes](output/experiment.csv), the free-minus-paid gap shrank by 3.375 orders per 1,000 assigned per week (95% CI 2.495 to 4.254 fewer). Like the early/late test, this reuses the same eight weeks and cannot establish novelty as the cause. The study never observed customers after the waiver ended. [See all persistence measures](output/habit.csv).

**Will restoring the fee suffice?** The [28-night scenarios](output/scenarios.csv) project a ₹172,677 loss with four stores per city at ₹25. With two stores and full savings, Gurugram needs to retain 88.7% of variable contribution and Hyderabad 82.7%. At 75% savings neither breaks even at full retention. The Store simulator lets you change these assumptions. At 90% retention and full savings, both cities have positive point estimates but the 95% intervals include losses. These bounds reflect sampling uncertainty in the arm means at the selected settings.

**Can repeat buying pay for the offer?** At ₹62.31 of recent paid contribution per order before stores, the free group would need 4,226 additional paid orders after withdrawal. A full rollout to 42,000 users would need 8,411. These [payback thresholds](output/payback.csv) recover only the waiver’s incremental night cost, assuming unchanged fixed costs and daytime demand. The ₹172,677 operating deficit above is a separate four-week projection. The trial ended before withdrawal.

**How long should the pilot run?** Four weeks can test whether the smaller footprint is workable. Under historical variability, each service test has only 19–41% power to rule out the proposed harm limit if service holds steady. Keep current coverage when the result is inconclusive. See the [pilot design](PILOT.md) and [service calculations](output/pilot.csv).

[![Night view of the Streamlit dashboard](output/dashboard.png)](https://zippto-night-owl-india.streamlit.app/)

## Explore the evidence

- **Dashboard** — Select a city to see stores, then a week for hourly demand. The operating filters apply to order metrics and the margin calculation. The randomized readout always uses the full experiment. No sign-in or API key is needed.
- **Ask the data** — paste any of the 12 questions from the brief or archive, or enter Q1 to Q12. These full-scope answers ignore filters and label the population. The input accepts 512 characters. For filtered questions, try “Which city has the worst night margin?”, “Week 8 lift”, “Night share by city” or “Paid forecast”. This is a rule-based question interpreter over precomputed results. Check the echoed scope. Compare one dimension at a time, such as “Week 1 vs week 8 orders” or “Control vs free orders per assigned user”. The most recent breakdown has a chart. “Refund rate” measures the refunded share of GMV per Q9. “What percentage of orders were refunded?” counts deliveries instead. “Highest loss” ranks total negative contribution. Add “per order” for unit losses. “Exactly once” counts single-order buyers. For refunded basket value the response shows both the gross baskets and actual refunds. The parser has a limited vocabulary. It does not execute user code.
- **Cleaning** — [ledger](output/audit.json), [duplicate breakdown](output/duplicates.csv), [city mapping](output/cities.csv) and [SQL](sql/01_clean.sql). Of 3,702 duplicate rows across all statuses, 3,461 are non-test deliveries. UTC is counted before deduplication. Refunds follow the original purchase.
- **Economics** — [calendar and margin logic](sql/02_margin.sql), [cost by city and band](output/economics.csv), [store-night checks](output/store_nights.csv) and [pricing scenarios](output/policy.csv). Night covers 00:00 inclusive to 04:00 exclusive IST. The cost sheet applies 22% to GMV less discounts and adds fees. Net GMV separately deducts refunds. A refund-adjusted sensitivity also loses money.
- **Experiment** — [balance](output/balance.csv), [estimates](output/experiment.csv), [daytime comparison](output/cohorts.json) and [statistical code](analysis/experiment.py). All 42,000 assigned customers enter the analysis. Repeated orders are grouped by customer. The weekly analysis compares early and late outcomes within customer. Report pages 6–9 cover uncertainty and limitations.
- **Forecast** — [ten rolling predictions per model](output/backtest.csv) and [four-week outlook](output/forecast.json). Only eight post-launch weeks exist. The 14,152-order forecast assumes unchanged policy. Scaling recent city-level control results instead gives 13,766 orders under a ₹25 fee. These projections use different methods. Their gap cannot isolate the fee effect. The only complete four-week backtest predicted 14,240 against 14,280 observed. It also informed model selection.
- **Staffing** — [28-day city plan](output/daily_plan.csv), [city-level pricing stability](output/city_forecast.csv) and [daily model errors](output/daily_backtest.csv). Use the last weekly volume, split by recent 28-day city shares, then divide each city total equally across nights. Average absolute error fell from 9.36 with weekday shares to 8.79 orders per city-night. In [four rolling one-week checks](output/daily_rolling.csv), it fell from 9.27 to 9.02. Both checks score all five rules on the same 112 city-nights. The flat allocation was added after inspecting the data. The ₹25 estimate scales control demand separately. Weekday profiles describe recent variation. Site averages assume equal loads.
- **AI use** — AI assisted in coding, analysis, writing and testing. Page 14 and the [AI judgment note](AI_JUDGMENT.md) trace a week-eight chat error from diagnosis to regression tests. The separate pandas check uses a different calculation path on the same source data.

## How to read the report

| Pages | Evidence |
|---|---|
| 1 | CFO decision, three supporting findings, risks and pilot limits |
| 2–3 | Raw ledger and city-level unit economics |
| 4–5 | Eight-week pricing estimates and 28-night footprint scenarios |
| 6–8 | Randomization, uncertainty, novelty and repeat behavior |
| 9 | Daytime demand and four-week forecast |
| 10 | City forecasts, paid scenarios and a city-night backtest |
| 11 | Payback, conditional uncertainty and service-test precision |
| 12–13 | All twelve answers alongside the executed queries |
| 14 | AI judgment, corrected errors and verification files |

The city-date cost ledger retains every enabled store bill even when no order can absorb it. For drill-down, an idle site's cost is shared over that city's other night orders on the same date. With zero city demand the ledger keeps the liability separately and unit margin is undefined. All 896 store-nights in v1.1 had deliveries.

## Run locally

Python 3.12. From the repository root, use a virtual environment. The dashboard uses only aggregates. No dataset download is needed to run it.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
~~~

## Rebuild and check

Use the original India AI Open [v1.1 ZIP](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip). Raw files and original customer IDs are excluded from the release. The build checks the archive hash before extracting to the ignored raw directory. Use a clean checkout. PDF generation on Ubuntu uses fonts-lato, fonts-dejavu-core and poppler-utils.

~~~bash
python -m pip install -r requirements-analysis.txt
bash verify.sh /path/to/1797833337810-zippto_night_owl_v1.1.zip
~~~

The script executes DuckDB SQL, generates the tables and dashboard data, checks the 12 answers independently, simulates four empty-demand cases, independently recomputes all six KPIs across 405 filter combinations, tests Streamlit controls and checks the PDF. The report is written for this fixed v1.1 snapshot. Its narrative is specific to these verified results.

With Chrome installed, run the following in the same environment to test the deployed app in fresh browser profiles. The tests check filters, drill-down, store uncertainty, city forecasts, chat comparisons and tab contrast without hovering. To test a local instance, substitute its address for the live URL.

~~~bash
python tests/browser.py https://zippto-night-owl-india.streamlit.app/
python tests/visibility.py https://zippto-night-owl-india.streamlit.app/
~~~
