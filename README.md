# Zippto Night Owl

**End the blanket fee waiver.** Night delivery lost ₹631,513 over eight weeks. Charging ₹25 looks viable in Bengaluru, while Gurugram and Hyderabad need a lower cost of staying open.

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

[![Night view of the Streamlit dashboard](output/dashboard.png)](https://zippto-night-owl-india.streamlit.app/)

## Explore the evidence

- **Dashboard** — Select a city to see stores, then a week for hourly demand. The operating filters apply to order metrics and the margin calculation. The randomized readout always uses the full experiment. No sign-in or API key is needed.
- **Ask the data** — try “Which city has the worst night margin?”, “Mumbai day AOV by week” or “Forecast”. This is a rule-based question interpreter over precomputed results. Check the echoed scope. It supports one city, band, week and arm at a time. It does not execute user code.
- **Cleaning** — [ledger](output/audit.json), [duplicate breakdown](output/duplicates.csv), [city mapping](output/cities.csv) and [SQL](sql/01_clean.sql). Of 3,702 duplicate rows across all statuses, 3,461 are non-test deliveries. UTC is counted before deduplication. Refunds follow the original purchase.
- **Economics** — [calendar and margin logic](sql/02_margin.sql), [cost by city and band](output/economics.csv), [store-night checks](output/store_nights.csv) and [pricing scenarios](output/policy.csv). Night covers 00:00 inclusive to 04:00 exclusive IST. The cost sheet applies 22% to GMV less discounts and adds fees. Net GMV separately deducts refunds. A refund-adjusted sensitivity also loses money.
- **Experiment** — [balance](output/balance.csv), [estimates](output/experiment.csv), [daytime comparison](output/cohorts.json) and [statistical code](analysis/experiment.py). All 42,000 assigned customers enter the analysis. Repeated orders are grouped by customer. The weekly analysis compares early and late outcomes within customer. Report pages 5–7 cover uncertainty and limitations.
- **Forecast** — [ten rolling predictions per model](output/backtest.csv) and [four-week outlook](output/forecast.json). Only eight post-launch weeks exist. The 14,152-order forecast assumes unchanged policy.
- **AI use** — AI assisted in coding, analysis, writing and testing. Page 10 documents a failed query and how it was corrected. The separate pandas check uses a different calculation path on the same source data.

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

The script executes DuckDB SQL, generates the tables and dashboard data, checks the 12 answers independently, simulates an empty store-night, reconciles 405 filter combinations, tests Streamlit controls and checks the PDF. The report is written for this fixed v1.1 snapshot. Its narrative is specific to these verified results.

With Chrome installed, run the following in the same environment to test the deployed app in fresh browser profiles. The tests check filters, drill-down, chat and tab contrast without hovering. To test a local instance, substitute its address for the live URL.

~~~bash
python tests/browser.py https://zippto-night-owl-india.streamlit.app/
python tests/visibility.py https://zippto-night-owl-india.streamlit.app/
~~~
