# What the AI-assisted work got wrong

Generative AI contributed to the analysis design, data profiling, SQL, statistical implementation, dashboard, writing, testing and release preparation. Dashboard questions use a local rule-based interpreter over published aggregates. There is no hosted language model in the answer path.

## One question that could have changed the decision

In [the earlier parser](https://github.com/d0nt0k/zippto-night-owl/blob/7aa2218/model.py#L114), “What is the lift in week 8?” matched a shortcut for the whole experiment. The resulting +14.85% could suggest the waiver was still driving strong demand at the end.

Using cleaned week-eight deliveries and **every** user assigned to each group gives 1,777 / 21,098 free and 1,761 / 20,902 control. The relative lift is (free rate / control rate − 1) × 100 = **−0.03%**. The absolute difference is −0.024 orders per 1,000 assigned, with a 95% interval of −6.32 to +6.27. This is inconclusive on its own. The stronger evidence for decay comes from comparing each user's early and late weeks, then comparing that change across randomized groups.

Six of eight questions chosen to probe weaknesses produced a wrong scope, measure or unit. The revised interpreter resolves scope first and shows denominators for rates. [The regression tests](tests/chat.py) cover all eight, unsupported cities and time ranges, the full-period lift and explicit overrides. All eight pass. This purposive sample cannot estimate accuracy on unfamiliar questions. Ask one measure at a time and check the displayed scope. The parser can still misinterpret novel phrasing.

## Checks beyond chat

- A missing alias on two CSV reads caused DuckDB to reject the assignment join. The corrected pipeline checks unique IDs, 42,000 matched assignments and complete order coverage.
- Exact raw duplicates alone would remove only 1,133 copies. The cleaning step canonicalizes cities and timestamps before comparing events, removing 3,702. An independent implementation uses one row per event ID and customer cities instead.
- [Independent calculations](tests/independent.py) rebuild the twelve answers and cross-period measures from the supplied files. They check numeric consistency. They cannot validate the assumptions behind future demand, store savings or post-waiver behavior.

## A second review caught unit errors

Passing the first eight challenge prompts left gaps. Asked for the city with the most repeat buyers, the interpreter ranked rates and returned Mumbai at 85.96%. Bengaluru has the most repeat buyers at 2,655. Asked for the percentage of orders refunded, it used the Q9 definition of refunded GMV share. Using 1,357 refunded deliveries over 29,343 night orders gives 4.62%. Q9 remains 2.72% of gross GMV.

The [expanded tests](tests/chat.py) distinguish these concepts, gross and net order value, discounts and time series. [Comparison checks](tests/comparisons.py) also reconcile 2,880 chart values to the operating cells. These are regression cases, not an independent accuracy benchmark. Charts reuse the answer calculations. A wrong interpretation can affect both, so check the unit and scope as well as the plot.

## Two more checks that changed the release

The question “Which city has the highest loss per order?” exposed a direction error. A larger loss has a lower signed margin. Hyderabad lost ₹52.14 per order, while Gurugram lost the most in total. [Paired wording checks](tests/intent.py) cover both directions and both units. [Independent calculations](tests/independent.py) rebuild rankings by week and arm from the source orders. The old 160-character input also cut off the sixth contest question. The [full prompt tests](tests/brief.py) now include wording from both sources and additional filtered queries. Matching complete reference questions to verified answers does not demonstrate general language understanding.

Weekday shares looked useful for staffing, but a simpler flat city allocation reduced average absolute error from 9.36 to 8.79 orders per city-night. The rolling one-week check also favored flat allocation. Both reused the same dates after inspection. The revised base plan stays level and shows the weekday pattern as historical context. Re-evaluate on new dates before adjusting shifts.
