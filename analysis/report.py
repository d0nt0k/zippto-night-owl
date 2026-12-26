"""Render the submission from the verified v1.1 outputs. Coordinates in points from top."""

import csv
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

W, H = A4
for f, name in [("R", "Regular"), ("B", "Bold"), ("K", "Heavy")]:
    pdfmetrics.registerFont(
        TTFont(f, "/usr/share/fonts/truetype/lato/Lato-" + name + ".ttf")
    )
pdfmetrics.registerFont(
    TTFont("Mono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
)
import os

os.environ["SOURCE_DATE_EPOCH"] = "1798243200"
c = Canvas("output/pdf/Night-Owl.pdf", pagesize=A4, invariant=1)
c.setCreator("Night Owl analysis pipeline")
c.setSubject("India AI Open | Eight weeks of delivery economics and experiment results")
c.setTitle("Night Owl | The cost of free delivery")
c.setAuthor("Zippto Night Owl analysis")
navy = "#142A48"
teal = "#006D67"
mint = "#DDF3EE"
red = "#B0402B"
gray = "#4D6178"
light = "#F1F5F9"
white = "#FFFFFF"
url = "https://zippto-night-owl-india.streamlit.app/"
repo = "https://github.com/d0nt0k/zippto-night-owl"


def js(name):
    return json.loads(Path("output/" + name + ".json").read_text())


def rows(name):
    return list(csv.DictReader(open("output/" + name + ".csv")))


answers = js("answers")
econ = rows("economics")
ex = rows("experiment")
policy = rows("policy")
meta = js("cohorts")
fc = js("forecast")
habit = rows("habit")
recovery = rows("payback")
base_case = recovery[1]
design = rows("pilot")
city_plan = fc["planning"]["city"]
assert base_case["rollout_target"] == "8411" and base_case["treated_target"] == "4226"
assert [round(float(r["power14"]) * 100) for r in design] == [41, 19, 25, 26]
paid = {r["city"]: r for r in rows("scenarios") if r["arm"] == "control"}
night, day = econ[:2]
network = fc["scenarios"]["control"]
g, h = paid["Gurugram"], paid["Hyderabad"]


def pct(r):
    return f"{float(r['threshold2']):.1%}"


assert [r["band"] for r in econ[:2]] == ["Night", "Day"]
assert (night["orders"], meta["repeat"], meta["buyers"], meta["both_halves"]) == (
    "29343",
    7687,
    8968,
    5865,
)
assert [round(float(r["delta"]), 2) for r in (ex[6], ex[10], habit[2], habit[3])] == [
    -12.48,
    -7.47,
    1.44,
    0.26,
]
assert round(float(policy[-1]["paid"]) / 100000, 2) == -3.68
assert round(100 * (float(ex[1]["free"]) / float(ex[1]["control"]) - 1), 2) == 14.85
assert round(float(ex[19]["delta"]) * 1000, 2) == -11.92
assert round(float(night["refund_adjusted_cm"]), 2) == -24.36
assert [round(float(v)) for v in (fc["point"], network["orders"], network["cm4"])] == [
    3538,
    13766,
    -172677,
]
assert (pct(g), pct(h)) == ("88.7%", "82.7%")
assert [
    int(r["removed"])
    for r in rows("duplicates")
    if r["status"] == "DELIVERED" and r["is_test"] == "False"
] == [3461]
assert js("audit")["raw"] - js("audit")["events"] == 3702


def label(x, y, txt, size=10, font="R", col=navy, right=False, limit=None):
    txt = str(txt)
    width = pdfmetrics.stringWidth(txt, font, size)
    if limit and width > limit:
        raise ValueError((round(width, 1), limit, txt))
    assert x + (-width if right else width) <= W - 20, (txt, x, width)
    c.setFillColor(HexColor(col))
    c.setFont(font, size)
    (c.drawRightString if right else c.drawString)(x, H - y, txt)


def box(x, y, w, h, col, r=0):
    c.setFillColor(HexColor(col))
    c.roundRect(x, H - y - h, w, h, r, fill=1, stroke=0)


def para(y, txt, x=39, w=517, size=11, lead=15.8, col=gray, font="R"):
    for line in simpleSplit(txt, font, size, w):
        label(x, y, line, size, font, col)
        y += lead
    return y


def page(num, section, title, deck):
    c.bookmarkPage("p" + str(num))
    c.addOutlineEntry(section.title(), "p" + str(num))
    box(0, 0, W, 6, teal)
    label(39, 37, "ZIPPTO    /    NIGHT OWL", 9, "K", teal)
    label(556, 37, section.upper(), 9, "B", gray, True)
    label(39, 83, title, 25, "K", navy, limit=517)
    assert para(110, deck, size=11.4, lead=15.6) < 154
    box(39, 792, 517, 1, "#DCE3ED")
    label(39, 812, "Zippto v1.1    /    INR    /    IST", 8.6, "B", gray)
    for x, t, u in [(305, "Live dashboard", url), (405, "SQL & evidence", repo)]:
        label(x, 812, t, 8.6, "B", teal)
        c.linkURL(u, (x, H - 816, x + 74, H - 800), relative=0)
    label(556, 812, f"{num:02}   /   14", 9, "K", navy, True)


def head(y, txt):
    label(39, y, txt, 14, "K")


def table(y, headers, values, widths, rh=23, size=9.6, align=1):
    assert sum(widths) == 517, widths
    for i, row in enumerate([headers] + values):
        box(39, y, 517, rh, navy if not i else (light if i % 2 else white))
        x = 39
        for j, (v, w) in enumerate(zip(row, widths)):
            right = j >= align
            col = white if i == 0 else (red if str(v).startswith("-") else navy)
            label(
                x + w - 7 if right else x + 7,
                y + rh * 0.5 + size * 0.34,
                v,
                size,
                "B" if i == 0 or j == 0 else "R",
                col,
                right,
                w - 11,
            )
            x += w
        y += rh
    return y


def note(y, title, body, height=76):
    box(39, y, 517, height, mint, 9)
    label(53, y + 21, title, 11.2, "K", teal)
    end = para(y + 39, body, 53, 488, 10.4, 14.4, navy)
    assert end - 10 <= y + height, (title, end, y + height)


def end():
    c.showPage()


def fmt(v):
    return f"{float(v):,.2f}"


def pv(v):
    return "<0.001" if float(v) < 0.001 else f"{float(v):.3f}"


def ci(r, k=3):
    return f"{float(r['lo']):.{k}f} to {float(r['hi']):.{k}f}"


page(
    1,
    "CFO memo   /   26 Dec 2026",
    "End the blanket fee waiver",
    "Restore ₹25 at night. Keep Bengaluru open and review Mumbai after four weeks. In Gurugram and Hyderabad, confirm staffing savings and coverage before testing two stores.",
)
box(39, 153, 517, 91, navy, 12)
for x, v, t in [
    (
        56,
        f"-₹{-float(night['contribution']) / 1e5:.2f} lakh",
        "8-week night contribution",
    ),
    (225, f"-₹{-float(night['cm_per_order']):.2f}", "Per night order"),
    (391, f"+₹{float(day['cm_per_order']):.2f}", "Per day order"),
]:
    label(x, 194, v, 21, "K", white)
    label(x, 219, t, 10, "B", "#9FE1D7")
for y, i, title, body in [
    (
        280,
        "1",
        "Volume falls short of the cost of opening",
        "The 29,343 night orders contributed ₹48.71 each before store costs. Keeping 16 stores open cost ₹70.23 per order. At the current mix, a store needs 47.2 orders per night to break even. The average was 32.7.",
    ),
    (
        384,
        "2",
        "How many later orders would repay the waiver?",
        f"Free delivery lifted orders per user by 14.85% and repeat across halves by 1.44 percentage points. It cost ₹12.48 per user before stores. At ₹{float(base_case['unit_cm']):.2f} each, a full rollout needs {int(base_case['rollout_target']):,} extra paid orders after withdrawal to recover only the waiver’s incremental night cost. That demand is unobserved.",
    ),
    (
        488,
        "3",
        "Two cities account for 84% of the loss",
        f"Gurugram and Hyderabad lost ₹5.29 lakh together. Even at ₹25 with four stores per city, the network would still lose an estimated ₹{-network['cm4'] / 1e5:.2f} lakh over 28 nights. With two stores each and full cost savings, the two cities need to retain {pct(g)} and {pct(h)} of variable contribution respectively.",
    ),
]:
    box(39, y - 16, 23, 23, mint, 6)
    label(47, y, i, 10, "K", teal)
    label(73, y, title, 13.3, "K")
    assert para(y + 21, body, 73, 481, 10.9, 15.7) < y + 95
note(
    585,
    "Use four weeks to check feasibility",
    "Randomize matched nights at ₹25. Require positive night contribution and a positive lower 95% bound on incremental all-day contribution. Proposed limits allow on-time delivery to fall by 2 percentage points and refunded GMV share to rise by 0.5 points. Keep four stores if either limit cannot be ruled out.",
    96,
)
head(708, "Why expansion should wait")
assert (
    para(
        730,
        "At 90% retention and full savings, both two-store profit intervals include losses. Labor commitments or slower routing add downside. Four weeks give only 19–41% power per service test under historical variability. Plan a separate fixed-sample test. Mumbai’s paid estimate also spans zero.",
        size=10.6,
        lead=14.5,
    )
    < 790
)
end()

page(
    2,
    "01   /   Data quality",
    "From 340,249 rows to 316,981 orders",
    "The raw file mixes sales, cancellations, refunds and copies of the same event. The audit below counts each removal once. Time and city repairs leave the row count unchanged.",
)
table(
    155,
    ["Ledger step", "Before", "Removed", "After"],
    [
        ["Normalize timestamps and cities", "340,249", "0", "340,249"],
        ["Collapse equivalent event IDs", "340,249", "3,702", "336,547"],
        ["Exclude flagged test events", "336,547", "900", "335,647"],
        ["Exclude cancellations", "335,647", "8,661", "326,986"],
        ["Move refunds to parent deliveries", "326,986", "10,005", "316,981"],
        ["Restrict to launch onward", "316,981", "143,255", "173,726"],
    ],
    [251, 88, 89, 89],
    24,
    10,
)
for y, title, body in [
    (
        355,
        "Time first",
        "102,224 UTC rows carry Z and match legacy_pos exactly. Add 330 minutes to these only. The other 238,025 are already IST. Ignoring the offset would change 17,710 raw band labels and put 201 raw rows on the wrong side of launch.",
    ),
    (
        445,
        "City and key checks",
        "Store IDs resolve 13 city spellings to four cities, changing 102,359 raw rows. For example, BLR and Bangalore both map to Bengaluru. Customer and rider cities agree on every delivery. All 42,000 assigned customers join exactly once.",
    ),
    (
        535,
        "Copies and tests",
        "Of 3,702 copies across all events, 3,461 were non-test deliveries. Only 1,133 matched every raw field. Normalization identified another 2,569. No conflicting IDs remain. Of 917 test flags, 17 were copies. Remove 870 test deliveries and 30 test cancellations.",
    ),
    (
        625,
        "Refunds belong to the purchase",
        "Strip the trailing -R from each refund ID and attach its positive magnitude to the original delivery. All 10,005 matched once. No refunds exceeded the basket. Posting was six hours later, so 4,303 would switch bands and 36 posted after the last service date.",
    ),
]:
    head(y, title)
    assert para(y + 20, body, size=10.6, lead=14.4) < y + 86
note(
    704,
    "Scope locked before aggregation",
    "3 Aug to 22 Nov covers 16 weeks. Launch was 28 Sep at 00:00 IST. Night includes midnight and ends just before 04:00. Day covers all remaining hours. All dates are in 2026.",
    69,
)
end()

page(
    3,
    "02   /   Unit economics",
    "Store costs turn a gain into a loss",
    "The supplied cost sheet applies 22% to gross merchandise value (GMV) after discounts, then adds the delivery fee. Contribution margin (CM) deducts rider, packaging and store costs.",
)


def per(r, k):
    return float(r[k]) / float(r["orders"])


bridge = []
for title, k in [
    ("Basket GMV", "gross"),
    ("Less discounts", "discounts"),
    ("Goods margin at 22%", None),
    ("Add delivery fee", "fees"),
    ("Net revenue", "revenue"),
    ("Less rider", "riders"),
    ("Less packaging", "packaging"),
    ("Before store cost", "before_store"),
    ("Less store cost", "occupied"),
    ("Contribution per order", "cm_per_order"),
]:
    bridge.append(
        [title]
        + [
            fmt(
                r[k]
                if k in ("cm_per_order", "before_store")
                else per(r, k)
                if k
                else 0.22 * (per(r, "gross") - per(r, "discounts"))
            )
            for r in econ[:2]
        ]
    )
table(147, ["INR per order", "Night", "Day"], bridge, [271, 123, 123], 21.4, 10)
head(412, "What each city earns per delivered order")
table(
    427,
    [
        "City",
        "Band",
        "Orders",
        "AOV",
        "Disc.",
        "Fee",
        "Revenue",
        "Rider",
        "Pack",
        "Store",
        "CM",
    ],
    [
        [
            r["market"],
            r["band"],
            f"{int(r['orders']):,}",
            fmt(per(r, "gross")),
            fmt(per(r, "discounts")),
            fmt(per(r, "fees")),
            fmt(per(r, "revenue")),
            fmt(per(r, "riders")),
            fmt(per(r, "packaging")),
            fmt(per(r, "occupied")),
            fmt(r["cm_per_order"]),
        ]
        for r in econ[2:]
    ],
    [67, 38, 48, 47, 40, 39, 54, 43, 36, 52, 53],
    21,
    8.6,
    2,
)
para(
    640,
    "Disc. means discount. All 16 stores cost ₹2,300 each for 56 nights, totaling ₹2,060,800. All 896 slots had orders. Each bill is split within its store-night. The city ledger retains costs even on empty nights, when per-order CM is undefined. Day orders carry no store cost.",
    size=10.6,
    lead=14.5,
)
note(
    697,
    "Refund sensitivity",
    "Refunds reduce net GMV. The stated revenue formula uses GMV less discounts. If refunded goods also reverse the 22% goods margin, night CM falls to -₹24.36 and day CM to ₹94.88. The decision holds.",
    81,
)
end()

page(
    4,
    "03   /   Operating choices",
    "Where could paid nights work?",
    "A store needs enough orders to cover ₹2,300 from contribution before store costs. These thresholds hold each city’s observed mix of fees, discounts and baskets constant.",
)
head(162, "Orders per enabled store-night")
label(39, 184, "Observed average", 9, "B", teal)
label(161, 184, "|  Break-even threshold", 9, "B", red)
for i, r in enumerate(sorted(econ[2::2], key=lambda r: -int(r["orders"]))):
    y = 214 + i * 34
    actual = int(r["orders"]) / 224
    threshold = 2300 / float(r["before_store"])
    label(39, y + 4, r["market"], 10.3, "B")
    box(128, y - 7, 295, 12, light, 3)
    box(128, y - 7, actual * 5.7, 12, teal, 3)
    box(128 + threshold * 5.7, y - 11, 2, 20, red)
    label(556, y + 4, f"{actual:.1f}   /   {threshold:.1f} needed", 10, "B", navy, True)
head(368, "Eight-week night contribution under a uniform fee")
label(
    39,
    388,
    "Scenario in INR. Bounds reflect uncertainty in the paid arm’s mean.",
    10,
    "R",
    gray,
)
table(
    403,
    ["Market", "All pay ₹25", "Paid scenario 95% interval", "All free"],
    [
        [
            r["city"],
            f"{float(r['paid']):,.0f}",
            f"{float(r['paid_lo']):,.0f} to {float(r['paid_hi']):,.0f}",
            f"{float(r['free']):,.0f}",
        ]
        for r in policy
    ],
    [100, 112, 202, 103],
    24,
    10,
)
para(
    571,
    "Multiply each arm’s variable CM per assigned customer by the eligible population, then subtract the full open-store bill once. The network row pools users. Its estimate differs slightly from adding city estimates because arm shares vary by city.",
    size=10.6,
    lead=14.6,
)
para(
    632,
    "Charging everyone may still leave a network loss of ₹3.68 lakh. This extrapolation assumes no capacity changes or customer spillovers. Each interval uses the arm’s user-level standard error, scaled by population. City comparisons are exploratory.",
    size=10.6,
    lead=14.6,
)
note(
    697,
    "What would make a smaller footprint worthwhile?",
    "One fewer staffed store saves at most ₹2,300 per night. Count only avoidable costs, then deduct lost variable contribution and extra travel or service costs. Measure displaced day demand too.",
    81,
)
end()
page(
    5,
    "04   /   Store pilot",
    "Can two stores cover the bill?",
    "Project 28 nights at ₹25 using weeks 5–8. For each city, scale orders and pre-store contribution per control user to all eligible users. Include non-buyers. Assume service stays constant.",
)
head(158, "A paid network would still lose money")
table(
    175,
    ["City", "Orders", "Variable CM", "4 stores", "95% CI for 4 stores"],
    [
        [
            city,
            f"{float(r['orders']):,.0f}",
            f"{float(r['variable']):,.0f}",
            f"{float(r['cm4']):,.0f}",
            f"{float(r['lo']):,.0f} to {float(r['hi']):,.0f}",
        ]
        for city, r in paid.items()
    ],
    [101, 66, 96, 89, 165],
    24,
    10,
)
assert (
    para(
        318,
        f"At ₹25, projected demand is {network['orders']:,.0f} orders and the loss is ₹{-network['cm4']:,.0f}. At ₹0, demand is {fc['scenarios']['free_delivery']['orders']:,.0f} and the loss is ₹{-fc['scenarios']['free_delivery']['cm4']:,.0f}. These scenarios use recent city averages. The current-mix forecast on page 9 uses week eight alone, so differences from that forecast combine price and method.",
        size=10.5,
        lead=14.5,
    )
    < 387
)
head(398, "What must survive a reduction in coverage?")
table(
    415,
    ["City", "3 stores, full", "2 stores, full", "Need with 2", "If 75% saved"],
    [
        [
            city,
            f"{float(r['cm3']):,.0f}",
            f"{float(r['cm2']):,.0f}",
            pct(r),
            f"{2.5 * float(r['site_bill']) / float(r['variable']):.1%}",
        ]
        for city, r in paid.items()
    ],
    [105, 104, 104, 100, 104],
    23,
    9.8,
)
assert (
    para(
        555,
        "Full means INR contribution with no lost variable earnings and full savings of ₹64,400 per closed site. With two open, divide the ₹128,800 bill by projected variable CM for break-even retention. Saving only 75% raises the bill to ₹161,000. A threshold above 100% means retention alone cannot close the gap.",
        size=10.6,
        lead=14.6,
    )
    < 622
)
assert (
    para(
        630,
        "Intervals cover sampling error in the mean contribution per assigned user. They omit routing, wage commitments, capacity and demand shifts. Mumbai changes sign against the eight-week estimate. Both intervals span zero.",
        size=10.5,
        lead=14.5,
    )
    < 687
)
note(
    696,
    "Pilot design",
    "Confirm coverage, then randomize two versus four stores across matched nights within each city and weekday. Keep the ₹25 fee fixed. Compare all-day contribution at the city-night level, including displaced sales, rerouting costs and refunds. Apply the service limits on page 1.",
    83,
)
end()

page(
    6,
    "05   /   Randomized experiment",
    "Free delivery raised order frequency",
    "Compare all 21,098 customers assigned free delivery with all 20,902 assigned control, including customers who never ordered. All assignments start on 28 September.",
)
head(158, "Assignment and exposure checks")
para(
    179,
    "The exact 50:50 binomial test gives p = 0.341. City mix is similar (chi-square p = 0.492). All 15,754 free-arm night deliveries cost ₹0 in fees and all 13,589 controls cost ₹25. Both arms paid ₹15 by day. Assignment integrity cannot be proved by balance alone.",
    size=10.7,
    lead=14.7,
)
table(
    234,
    ["Baseline", "Control", "Free", "Std. diff.", "p-value"],
    [
        [
            r["metric"],
            fmt(r["control"]),
            fmt(r["free"]),
            f"{float(r['smd']):.3f}",
            pv(r["p"]),
        ]
        for r in rows("balance")[:3]
    ],
    [145, 96, 96, 90, 90],
    22,
    9.8,
)
para(
    344,
    "Tenure differs by 2.95 days, a small standardized difference. Adjusting for tenure, city and pre-launch orders gives +0.0968 night orders and -₹12.48 variable CM per user, close to the unadjusted results.",
    size=10.5,
    lead=14.3,
)
head(406, "Eight-week night outcomes")


def estimate(r):
    k = 3 if r["metric"].startswith("Orders") else 2
    return (
        [r["metric"]]
        + [f"{float(r[key]):.{k}f}" for key in ("control", "free", "delta")]
        + [ci(r, k), pv(r["p"])]
    )


table(
    420,
    ["Measure", "Control", "Free", "Change", "95% CI for change", "p-value"],
    [estimate(r) for r in ex[:8]],
    [155, 58, 53, 61, 133, 57],
    22,
    9.1,
)
para(
    641,
    "Conversion and repeat require one and two night orders respectively, among all assigned users. Changes are percentage points (pp). The waiver can change who buys, so orders per buyer can reflect selection. AOV is GMV per order. Money is in INR.",
    size=10.4,
    lead=14.2,
)
note(
    697,
    "The fee decision depends on variable contribution",
    "Allocating a fixed store bill to more orders changes the arm’s share of that bill. Holding hours constant, use the pre-store effect of -₹12.48 per assigned user. CM per order and per user above include the observed allocation.",
    81,
)
end()

page(
    7,
    "06   /   Persistence and uncertainty",
    "The lift largely disappeared by week 8",
    "Orders per assigned user rose by 14.85% over eight weeks (95% CI 10.09% to 19.83%). The difference was concentrated near launch. Each week uses the original assignment denominator.",
)
head(159, "Additional night orders per 1,000 assigned users")
label(
    39,
    179,
    "Free minus control. Vertical lines are pointwise 95% intervals.",
    10,
    "R",
    gray,
)


def pos(v):
    return 323 - v * 3.1


for tick in [-10, 0, 10, 20, 30, 40]:
    box(72, pos(tick), 479, 1, "#899AAF" if tick == 0 else "#DAE3EC")
    label(62, pos(tick) + 3, tick, 9, "R", gray, True)
for i, r in enumerate(ex[11:19]):
    x = 102 + 60 * i
    lo, hi, mid = [pos(float(r[k]) * 1000) for k in ("lo", "hi", "delta")]
    box(x - 1, hi, 2, lo - hi, teal)
    box(x - 5, hi, 10, 1.3, teal)
    box(x - 5, lo, 10, 1.3, teal)
    box(x - 4, mid - 4, 8, 8, navy, 4)
    label(x - 7, 371, r["metric"], 9, "B")
table(
    394,
    ["Orders per 1,000"] + ["W" + str(i) for i in range(1, 9)],
    [
        [label_] + [f"{1000 * float(r[key]):.2f}" for r in ex[11:19]]
        for key, label_ in [
            ("control", "Control"),
            ("free", "Free delivery"),
            ("delta", "Difference"),
        ]
    ],
    [117] + [50] * 8,
    22,
    9.4,
)
trend = next(r for r in ex if r["metric"] == "Weekly slope")
assert float(trend["p"]) < 0.001
head(519, "Does the finding depend on splitting the trial in half?")
para(
    540,
    f"The weekly gap fell by 11.92 orders per 1,000 assigned users from weeks 1–4 to 5–8 (95% CI 7.92 to 15.93 fewer). Fitting a line to each user’s eight counts gives a decline in the gap of {-1000 * float(trend['delta']):.3f} per 1,000 per week (95% CI {-1000 * float(trend['hi']):.3f} to {-1000 * float(trend['lo']):.3f} fewer). Both p < 0.001. These checks reuse the same users. Novelty is one possible explanation.",
    size=10.5,
    lead=14.5,
)
head(634, "How uncertainty was calculated")
para(
    655,
    "Each customer is one independent unit. Arm differences use two-sided normal tests with separate arm variances. For a ratio R = sum(Y) / sum(X), the user contribution to variance is based on (Y - R × X) / mean(X). The relative lift interval uses the log ratio. Adjusted regressions use HC1 robust standard errors.",
    size=10.5,
    lead=14.4,
)
para(
    727,
    "Orders per assigned user is the main demand measure. Other tests are exploratory with no multiplicity adjustment. Shared stores may create interference. Intervals for allocated CM also condition on observed cost splits.",
    size=10.5,
    lead=14.4,
)
end()

page(
    8,
    "07   /   Repeat behavior",
    "A stronger case for repeat than reach",
    "More people in the free group ordered in both halves of the experiment. The number ordering at least once in the final four weeks was much closer across groups.",
)
head(157, "Three ways to measure repeat")
for x, value, cap in [
    (39, meta["repeat"], "2+ orders"),
    (217, meta["both_halves"], "In both halves"),
    (395, meta["buyers"], "Any night order"),
]:
    box(x, 173, 161, 69, light, 9)
    label(x + 13, 201, f"{value:,}", 18, "K", teal)
    label(x + 13, 223, cap, 10, "B")
assert (
    para(
        266,
        f"Among {meta['buyers']:,} night buyers, {meta['repeat'] / meta['buyers']:.2%} placed at least two orders (Q8), and {meta['both_halves'] / meta['buyers']:.2%} bought in both halves. These buyer-only rates describe the people who ordered. The waiver can change who becomes a buyer, so the comparison below keeps all 42,000 assignments.",
        size=10.7,
        lead=14.6,
    )
    < 320
)
head(334, "What changed per assigned customer?")
table(
    352,
    ["Outcome", "Control", "Free", "Change", "95% CI", "p-value"],
    [
        [r["metric"]]
        + [f"{float(r[k]):.{precision}f}" for k in ["control", "free", "delta"]]
        + [ci(r, precision), pv(r["p"])]
        for r, precision in zip(habit, [2, 2, 2, 2, 4, 4, 5, 2])
    ],
    [137, 65, 65, 62, 132, 56],
    22,
    9.35,
)
assert (
    para(
        573,
        "First four rows show percentages and changes in percentage points. Both halves requires a purchase in weeks 1–4 and in weeks 5–8. W8 variable CM is in rupees before stores. These exploratory comparisons use user-level, unadjusted tests.",
        size=10.4,
        lead=14.1,
    )
    < 624
)
assert (
    para(
        636,
        "The free group placed 0.0244 more orders per user in weeks 5–8, yet the change in active share was uncertain. By week eight the order gap was near zero and variable CM was ₹2.17 lower per assigned user. Repeat during the offer does not establish persistence after it ends.",
        size=10.5,
        lead=14.5,
    )
    < 697
)
note(
    698,
    "How to test a lasting habit",
    "Restore ₹25 for both groups. Keep coverage fixed in the follow-up markets and compare the original arms over four more weeks. Measure night orders and all-day variable CM per assigned user, including zeros. Run the store pilot separately.",
    81,
)
end()

page(
    9,
    "08   /   Daytime demand and forecast",
    "No clear daytime payoff",
    f"Night buyers averaged 3.439 day orders versus 3.437 for others. The raw difference was {meta['raw_day_diff']:+.3f} (Welch 95% CI {meta['raw_day_lo']:+.3f} to {meta['raw_day_hi']:+.3f}). Buyers self-select. Both groups include users with zero day orders.",
)
table(
    148,
    ["Day orders per customer", "Night buyers", "Others", "Difference"],
    [
        ["Before launch", "3.454", "3.399", "+0.055"],
        ["After launch", "3.439", "3.437", "+0.002"],
    ],
    [189, 111, 100, 117],
    24,
    10,
)
para(
    244,
    "Adjusting for pre-launch orders, tenure, city and assignment gives a difference of -0.033 day orders (95% CI -0.089 to +0.022). In the randomized comparison, the waiver changed day orders by +0.033 per assigned user (95% CI -0.026 to +0.091, p = 0.275).",
    size=10.6,
    lead=14.8,
)
note(
    306,
    "Across both day and night",
    "The estimated daytime contribution gain of ₹5.01 per assigned user is uncertain. Including nights, the waiver reduced variable contribution by ₹7.47 per assigned user (95% CI ₹1.16 to ₹13.77 lost, exploratory p = 0.020).",
    82,
)
head(427, "Plan for 14,152 night orders over four weeks")
para(
    448,
    "Forecast origin is 22 November. Keep the observed policy mix and store footprint constant. With eight weeks available, the best of three simple rules carries last week’s 3,538 orders forward. A flat path expresses limited evidence about trend.",
    size=10.7,
    lead=14.8,
)
table(
    507,
    ["Week beginning", "23 Nov", "30 Nov", "07 Dec", "14 Dec"],
    [
        ["Night orders"] + [f"{fc['point']:,.0f}"] * 4,
        ["Recent-level range"] + [f"{fc['low']:,.0f} - {fc['high']:,.0f}"] * 4,
    ],
    [137, 95, 95, 95, 95],
    24,
    9.6,
)
head(606, "Backtest with earlier information only")
para(
    626,
    "Train through weeks 4 to 7 in turn. Across ten overlapping forecasts, weekly MAE was 45.4 for last week, 67.3 for a two-week mean and 122.8 for a four-week mean. Only week 4 permits a full four-week test. The rules predicted 14,240, 14,702 and 15,063 respectively against 14,280 actual. The selected rule missed by 40 in total and 32 per week on average in absolute terms.",
    size=10.6,
    lead=14.8,
)
para(
    715,
    "The range uses the recent four-week mean ± t(3) × sample SD × √1.25 for a single week under stable, independent normal demand. This separate 95% sensitivity assumes a constant level. The backtest also selected the model. For the paid scenario see page 5.",
    size=10.5,
    lead=14.6,
)
end()

page(
    10,
    "09   /   Demand by city",
    "Staffing at the proposed ₹25 fee",
    "The current-mix plan allocates 14,152 orders by city share, evenly across nights. The ₹25 plan scales each city’s paid orders per assigned user over weeks 5–8. Both keep four stores open per city.",
)
head(159, "Four weeks of demand and a nightly baseline")
table(
    176,
    [
        "City",
        "Mix total",
        "₹25 total",
        "Mix / night",
        "₹25 / night",
        "₹25 / site-night",
    ],
    [
        [
            r["city"],
            f"{r['current']:,.1f}",
            f"{r['paid_late']:,.1f}",
            f"{r['current_nightly']:.1f}",
            f"{r['paid_nightly']:.1f}",
            f"{r['paid_nightly'] / 4:.1f}",
        ]
        for r in city_plan
    ],
    [93, 76, 78, 80, 85, 105],
    23,
    9.5,
)
assert (
    para(
        312,
        "Each city gets its share of the latest weekly volume based on the past 28 nights. The last column assumes equal loads across sites at ₹25. With only four examples of each weekday, treat historical peaks as provisional. Check local capacity before assigning shifts.",
        size=10.5,
        lead=14.4,
    )
    < 373
)
head(384, "Can the weekly forecast guide daily staffing?")
table(
    401,
    ["Allocation rule", "Four weeks", "Rolling one week"],
    [
        [
            method,
            f"{score:.2f} orders",
            f"{fc['planning']['rolling_mae'][method]:.2f} orders",
        ]
        for method, score in sorted(
            fc["planning"]["city_day_mae"].items(), key=lambda pair: pair[1]
        )
    ],
    [275, 112, 130],
    20,
    10,
)
assert (
    para(
        535,
        "Mean absolute error across the same 112 city-nights in weeks 5–8. Use 28 days of history to predict four weeks from week 4 or one week from weeks 4 to 7. Splitting city totals evenly beat weekday shares on average. This rule was added after seeing these dates. Future accuracy remains untested.",
        size=10.3,
        lead=14,
    )
    < 604
)
head(610, "A separate stability check for the paid plan")
early = sum(r["paid_early"] for r in city_plan)
mumbai = next(r for r in city_plan if r["city"] == "Mumbai")
assert (
    para(
        630,
        f"Projecting control demand from weeks 1–4 gives {early:,.0f} orders versus {network['orders']:,.0f} from weeks 5–8. The earlier estimate was {1 - early / network['orders']:.1%} lower. Neither period observed a fully paid network. Restoring the fee could change shared capacity or customer behavior.",
        size=10.6,
        lead=14.5,
    )
    < 690
)
note(
    696,
    "Why Mumbai needs a review",
    f"At the same fee and footprint, estimated four-week contribution moved from a loss of ₹{-mumbai['paid_cm_early']:,.0f} to a gain of ₹{mumbai['paid_cm_late']:,.0f}. The recent interval includes zero. Track actual staffing bills, paid demand and refunds before making a long-term commitment.",
    82,
)
end()

page(
    11,
    "10   /   Decision thresholds",
    "What would change the decision?",
    "The thresholds below cover only the waiver’s incremental night cost. At ₹25 the network still faces a projected ₹1.73 lakh deficit over 28 nights with four stores per city.",
)
head(155, "Extra paid orders needed after withdrawal")
table(
    172,
    ["Unit CM", "Extra / user", "Free group · 21,098", "Full rollout · 42,000"],
    [
        [
            f"₹{float(r['unit_cm']):.2f}",
            f"{float(r['extra_per_user']):.3f}",
            f"{int(r['treated_target']):,}",
            f"{int(r['rollout_target']):,}",
        ]
        for r in recovery[:3]
    ],
    [85, 96, 165, 171],
    21,
    10,
)
assert (
    para(
        275,
        f"Divide the ₹12.48 incremental loss per assigned user by paid variable CM per order. The middle row uses the projected paid totals on page 5. Other rows vary unit CM by ±20%. Round total orders up using full precision. Assume no new fixed costs or lost day sales. Crediting the uncertain daytime gain instead gives {int(recovery[4]['rollout_target']):,} orders for a full rollout.",
        size=10.4,
        lead=14.2,
    )
    < 339
)
head(352, "Two sites at 90% retention and full savings")
table(
    368,
    ["City", "28-night CM", "Conditional 95% interval", "Savings needed"],
    [
        [
            r["city"],
            f"{float(r['pilot_cm']):,.0f}",
            f"{float(r['pilot_lo']):,.0f} to {float(r['pilot_hi']):,.0f}",
            f"{float(r['pilot_savings']):.1%}",
        ]
        for r in (g, h)
    ],
    [105, 103, 180, 129],
    22,
    9.7,
)
assert (
    para(
        453,
        "Figures in INR. Multiply the bounds on variable earnings by 90% and deduct ₹128,800. Only sampling error is included. The last column gives the share of closed-store bills that must be avoidable. Both cities could still lose money.",
        size=10.4,
        lead=14.1,
    )
    < 498
)
head(513, "Can four weeks rule out service harm?")
table(
    527,
    ["City", "Harm", "Limit", "Margin", "Power", "Pairs at 90%"],
    [
        [
            r["city"],
            "On-time drop" if r["measure"] == "ontime" else "Refund share rise",
            r["limit"] + " pp",
            f"{float(r['margin14']):.2f} pp",
            f"{float(r['power14']):.1%}",
            r["pairs90"],
        ]
        for r in design
    ],
    [89, 115, 65, 74, 72, 102],
    20,
    9.2,
    2,
)
assert (
    para(
        645,
        "Use historical variation from 28 weekday-matched pairs per city. For 14 pilot pairs, report one-sided 95% t margins. Power assumes zero true harm and independent normal differences. Sample sizes target 90% per test in whole weekday blocks. Future variance may differ.",
        size=10.35,
        lead=14,
    )
    < 693
)
note(
    697,
    "Set the decision rule before the confirmatory test",
    "Require both upper harm bounds below their limits. If inconclusive, retain coverage. Use pilot variance and the minimum worthwhile profit gain to size a separate fixed-sample test. See PILOT.md for the full design and stopping rules.",
    81,
)
end()

for num, start, stop in [(12, 0, 6), (13, 6, 12)]:
    page(
        num,
        "11   /   SQL answer table   •   " + str(num - 11) + " of 2",
        "Business questions " + ("1 to 6" if num == 12 else "7 to 12"),
        "DuckDB queries run after 01_clean.sql and 02_margin.sql. Launched contains delivered orders from 28 September onward. Raw retains all source rows. Results use unrounded inputs.",
    )
    y = 149
    for a in answers[start:stop]:
        q = a["id"]
        sql = a["sql"].splitlines()
        result = a["answer"]
        if q == 2:
            result = result.replace(" · Gurugram", "\nGurugram")
        if q == 12:
            result = result.replace("lift_pct", "lift") + "%"
        height = 55 + len(sql) * 11.4 + result.count("\n") * 13
        if num == 12:
            height += 2
        else:
            height -= 3
        box(39, y, 517, height, light, 7)
        label(51, y + 17, f"{q:02}     " + a["title"], 10.6, "K")
        for j, row in enumerate(result.splitlines()):
            label(51, y + 34 + 13 * j, row, 10.5, "B", teal, limit=487)
        for j, line in enumerate(sql):
            label(
                51,
                y + 50 + 13 * result.count("\n") + 11.4 * j,
                line,
                8.8,
                "Mono",
                navy,
                limit=489,
            )
        y += height + 9
    print("answers end", y)
    if num == 12:
        note(
            y + 4,
            "On-time service depends on the promise",
            "At night the promise is 15 minutes, versus 10 by day. At a common 10-minute cutoff, 28.35% of night deliveries qualify versus 66.58% by day. Mean times are 12.51 and 9.12 minutes respectively.",
            81,
        )
    elif y < 752:
        para(
            y + 13,
            "Repeat counts 7,687 of 8,968 night buyers. Q12 includes every assigned user via the left join. Only the delivery table is filtered to night.",
            size=10.5,
            lead=14,
        )
    end()

page(
    14,
    "12   /   AI judgment and verification",
    "What was checked, and what failed",
    "Generative AI assisted with data profiling, SQL, statistical code, the dashboard, report drafting and test design. The files below expose both the calculations and the checks.",
)
head(158, "How a chat answer overstated the case for free delivery")
assert (
    para(
        180,
        "Asked “What is the lift in week 8?”, the AI-written chat returned +14.85%. It matched “lift” before reading the week. That eight-week average could have justified extending the waiver on the mistaken belief that the early demand gain lasted.",
        size=10.8,
        lead=14.4,
    )
    < 244
)
assert (
    para(
        241,
        "Recounting orders by assignment gave 1,777 / 21,098 free versus 1,761 / 20,902 control. Dividing the two rates and subtracting one gives -0.03%. The revised chat resolves scope and units first and shows both denominators. Six of eight targeted prompts originally failed. All eight now pass. This small challenge set cannot measure general accuracy.",
        size=10.8,
        lead=14.4,
    )
    < 316
)
head(321, "Cross-checking the analysis")
assert (
    para(
        342,
        "Fresh prompts caught another error. The chat returned 2.72% of GMV for the share of refunded orders. Counting deliveries gives 1,357 / 29,343 = 4.62%. Both measures now have separate tests. Independent pandas calculations reproduce all 12 answers.",
        size=10.6,
        lead=13.6,
    )
    < 386
)
head(395, "Evidence map")
table(
    411,
    ["Repository file", "What to verify"],
    [
        ["output/duplicates.csv", "Copies by status and test flag"],
        ["output/cities.csv", "Every original spelling and canonical city"],
        ["sql/02_margin.sql", "Calendar, bill allocation and cost build-up"],
        ["tests/independent.py", "Separate pandas check of the 12 SQL results"],
        ["analysis/experiment.py", "User-level inference and adjusted estimates"],
        ["output/backtest.csv", "All forecast origins, predictions and errors"],
        ["tests/chat.py", "Scope, units and previous incorrect answers"],
        ["tests/browser.py", "Fresh browser interaction test"],
    ],
    [202, 315],
    22.7,
    9.7,
    2,
)
head(647, "Using the dashboard")
para(
    668,
    "Select a city, hour band, launch week and group. Open the store or hour breakdown. Repeat is recalculated within each selection. Experiment keeps network scope. Ask the data uses fixed rules. Compare two cities or enter Q1 to Q12 for full-scope answers. Check the displayed units and filters for unfamiliar wording.",
    size=10.5,
    lead=14.7,
)
para(
    747,
    "Source files come from India AI Open, Zippto Night Owl v1.1, including the cost sheet and questions. Financial figures are contribution under the specified costs. They exclude unspecified overhead.",
    size=9.6,
    lead=13.3,
)
end()
c.save()
