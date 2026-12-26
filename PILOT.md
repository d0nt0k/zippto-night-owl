# Testing fewer night stores at ₹25

**Decision.** Treat four weeks as a feasibility check. Maintain four stores when evidence is inconclusive. Do not commit to closures based on a scenario or on a short pilot.

## Before randomization

1. Confirm staffing contracts, rerouting costs and coverage. At 90% retained variable contribution, two stores require savings of at least 98.5% of closed-site costs in Gurugram and 91.2% in Hyderabad to cover the remaining bill. Verify these assumptions with operations.
2. Keep the same fee for both schedules. Choose the two sites and eligibility rules before looking at pilot outcomes. Run any customer habit follow-up in separate markets or periods with constant coverage.
3. Pair the same weekdays in consecutive weeks within each city. Randomly assign one date in each pair to two stores and the other to four. Analyze by assigned schedule, including noncompliance. Record outages, stockouts, unserved requests, rejected baskets and cross-city routing. Do not omit low-volume nights.
4. Define the full operating day as 00:00–24:00 IST. Attribute refunds to the original order and wait for the same refund maturity in each arm. Track same-day displacement, carryover and external shocks. If effects spill into subsequent dates, switch to longer blocks and redo the design calculations before a confirmatory run.

## What counts as success

- The primary outcome is the mean within-pair increase in all-day contribution, including actual avoidable staffing costs, extra routing and any implementation costs. Apply the cost-sheet definition consistently. Report a separate refund-adjusted sensitivity. Require the lower end of its two-sided 95% interval to exceed zero. Require positive absolute night contribution for ongoing operation as well.
- Give each city-night equal weight. Define harms as the four-store minus two-store on-time delivery percentage, and the two-store minus four-store refunded share of gross GMV. Use the original delivery promise. Require the one-sided 95% upper bounds on both paired mean harms to be below 2 and 0.5 percentage points respectively. These are proposed business limits. Escalate any missing service denominator or material loss of coverage for operational review. Do not record it as zero harm.
- Decide separately in each prespecified city. Require all conditions to pass. Stop for serious operational harm. If the evidence is inconclusive, maintain current coverage. Do not re-test each week until the gates pass.

## Why four weeks is too short for a decision

[Planning calculations](output/pilot.csv) use 28 observed same-weekday pairs per city from weeks 1–2, 3–4, 5–6 and 7–8. The SD of the differences is a noise proxy. The historical fee mix and four-store operations could understate variability after a change.

For 14 pairs, the one-sided margin equals the 95th percentile of Student's t with 13 degrees of freedom times paired SD divided by √14. Under independent normal pair differences, the [sample-size calculation](analysis/pilot.py) uses a noncentral t distribution with noncentrality equal to the harm limit times √n divided by the SD, assuming zero true harm. It searches multiples of seven pairs to preserve weekday balance.

At 90% marginal power per service test, the estimated binding requirements are 182 pairs in Gurugram and 119 in Hyderabad. These imply 52 and 34 weeks at one pair per two nights. This is a warning about precision, not a recommendation to run a year-long test. Power for each service measure does not ensure the business or joint decision will pass.

Use the feasibility data to reassess variance, capacity, compliance and carryover under paid operation. Finance must specify the smallest worthwhile all-day gain, then size the primary endpoint and both safeguards before a separate fixed-sample confirmatory run. If impractical, retain the current footprint and seek other verified cost savings.
