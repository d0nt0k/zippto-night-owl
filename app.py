"""Night Owl | Streamlit dashboard for the Zippto delivery experiment."""

from html import escape
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from analysis.scenarios import simulate
from model import (
    LABELS,
    NAMES,
    OPTIONS,
    WEEKS,
    ask,
    fmt,
    get,
    money,
    read,
    scope,
    split,
)

st.set_page_config(
    page_title="Night Owl | Zippto", layout="wide", initial_sidebar_state="collapsed"
)


@st.cache_resource
def cached(version):
    return read()


data = cached(Path("data/cube.json").stat().st_mtime_ns)


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def caption(text):
    html(
        f'<div class="owl sub" style="color:#405470;font-size:14px">{escape(text)}</div>'
    )


html("""<style>
header[data-testid=stHeader],#MainMenu,footer,[data-testid=stToolbar]{display:none!important}
.stApp{background:#f6f7fa;color:#142945;color-scheme:light}
.stApp [role="tablist"]{
 display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px!important;
 padding:5px!important;margin:6px 0 10px;border-radius:14px;
 background:#e7edf3!important;height:auto!important;overflow:visible!important
}
.stApp [role="tablist"] [role="tab"]{
 color:#183555!important;background:#fff!important;border:1px solid #c9d5e2!important;
 border-radius:10px!important;justify-content:center!important;min-width:0!important;
 padding:10px 8px!important;min-height:46px;height:auto!important;width:100%!important;
 opacity:1!important;white-space:normal!important;transition:background .12s ease
}
.stApp [role="tab"] :is(p,span,div){
 color:inherit!important;font-weight:650!important;font-size:15px!important;
 line-height:1.3!important;white-space:normal!important;text-align:center;
 overflow:visible!important;text-overflow:clip!important
}
.stApp [role="tablist"] [role="tab"]:hover{background:#d7f1eb!important;color:#075951!important}
.stApp [role="tablist"] [role="tab"][aria-selected="true"]{
 background:#08635d!important;color:#fff!important;border-color:#08635d!important
}
.stApp [role="tablist"] [role="tab"]:focus-visible{outline:3px solid #2465ae!important;outline-offset:1px}
.stApp [data-baseweb="tab-highlight"],.stApp [data-baseweb="tab-border"]{display:none!important}
.stApp [data-baseweb="select"] :is(div,span,input,svg){color:#142945!important}
.stApp [data-baseweb="select"] svg{fill:currentColor!important}
.stApp [data-testid="stCaptionContainer"] p,.stApp [data-testid="stCaptionContainer"]{color:#405470!important}
.stApp [data-testid="stAlert"] [role="alert"]{background:#e3eff9!important;color:#173c61!important}
.stApp [data-testid="stAlert"] :is(p,svg){color:#173c61!important}
.stApp [data-testid="stForm"]{background:white;border:1px solid #cbd7e2}
.stApp [data-baseweb="input"],.stApp [data-baseweb="input"] div,.stApp [data-baseweb="input"] input{
 background:#f2f6fa!important;color:#142945!important;caret-color:#142945!important
}
.stApp [data-baseweb="input"] input::placeholder{color:#52657b!important}
.stApp [data-testid="stFormSubmitButton"] button{background:#08635d!important;color:white!important;border-color:#08635d!important}
.stApp [data-testid="stFormSubmitButton"] button p{color:white!important}
.stApp [data-testid="stChatMessage"]{background:#edf3f9!important}
.stApp [data-testid="stChatMessageContent"] :is(p,pre,div){color:#142945!important}
.pilot{grid-template-columns:repeat(4,minmax(0,1fr))!important}
@media(max-width:1050px){.stApp [role="tablist"]{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:800px){
 .stApp [role="tablist"]{grid-template-columns:repeat(2,minmax(0,1fr))}
 .stApp [role="tab"] :is(p,span,div){font-size:14px!important}
 .stApp [role="tablist"] [role="tab"]{padding:9px 3px!important}
}
.block-container{max-width:1260px;padding:24px 32px 48px}
[data-testid=stVerticalBlock]{gap:.88rem}
.stApp label p,.stApp [data-testid=stWidgetLabel] p{font-size:14px;font-weight:600;color:#405470!important}
div[data-baseweb=select]>div{background:white;border:1px solid #d6deea;color:#142945}
.owl{font-family:Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums;color:#142945}
.mast{margin-bottom:14px;background:#132947;color:#fff;padding:24px 30px;border-radius:18px;display:flex;gap:20px;justify-content:space-between;align-items:center}
.brand{font-size:11px;font-weight:750;color:#88ded3;letter-spacing:2.4px}
.name{font-weight:710;letter-spacing:-1.6px;font-size:36px;line-height:1.24;margin:4px 0}
.sub{font-size:13px;color:#52657b;line-height:1.55}.mast .sub{color:#d4dfef}
.mast a{color:#fff!important;display:inline-block;padding:9px 15px;border:1px solid #74859d;border-radius:20px;text-decoration:none;font-size:13px}
.tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
.tile,.sheet{background:white;border:1px solid #e1e6ef;border-radius:15px;padding:16px}
.tile{padding:16px 12px;min-width:0;overflow-wrap:anywhere}.num{font-size:clamp(16px,1.48vw,23px);letter-spacing:-.6px;font-weight:680;line-height:1.6}
.sheet{padding:20px 22px;min-width:0}.deck{display:grid;grid-template-columns:1.25fr 1fr;gap:14px}
.title{font-weight:680;font-size:17px;letter-spacing:-.35px;margin-bottom:2px}
.chart{height:142px;align-items:end;display:flex;gap:10px;margin:18px 0 8px}
.series{flex:1;min-width:0;text-align:center;font-size:12px;color:#435b75}
.bar{border-radius:5px 5px 1px 1px;background:#80c8c2;margin:5px auto;max-width:54px}
.series:hover .bar{background:#087870}
.line{display:grid;grid-template-columns:105px 1fr 87px;align-items:center;font-size:13px;gap:10px;margin:15px 0}
.track{height:10px;border-radius:3px;background:#eff2f6}.track div{height:100%;border-radius:3px}
.caption{margin:12px 0;font-size:13px;background:#e6f1f2;padding:12px 16px;border-radius:10px;color:#145954}
.owl td{color:#142945;background:transparent}.owl table{width:100%;border-collapse:collapse;font-size:13px}.owl td,.owl th{border:none!important;text-align:right!important;padding:10px 9px!important;white-space:nowrap}
.owl td:first-child,.owl th:first-child{text-align:left!important}.owl th{color:#52657b;background:#f2f5f9}
.owl tr+tr{border-top:1px solid #ecf0f4}.owl tr:hover{background:#eff9f7}
@media(max-width:1110px){.tiles{grid-template-columns:repeat(3,1fr)}.deck{grid-template-columns:1fr}}
@media(max-width:650px){.tiles,.pilot{grid-template-columns:repeat(2,minmax(0,1fr))!important}.mast{flex-wrap:wrap;padding:18px}.block-container{padding:12px}.sheet{padding:14px}.line{grid-template-columns:80px 1fr 76px}.chart{gap:2px}.series{font-size:10px}}
</style>""")
html("""<div class="owl mast"><div><div class="brand">ZIPPTO &nbsp; / &nbsp; FINANCE &amp; GROWTH</div>
<div class="name">Night Owl</div><div class="sub">28 Sep – 22 Nov 2026 &nbsp; · &nbsp; Delivered orders &nbsp; · &nbsp; IST</div></div>
<a href="https://github.com/d0nt0k/zippto-night-owl/blob/main/output/pdf/Night-Owl.pdf" target="_blank">CFO memo &amp; report</a></div>""")


def color(v):
    return "#b04130" if v < 0 else "#08766c"


def tile(label, value, style=""):
    return f'<div class="tile"><div class="sub">{label}</div><div class="num" style="{style}">{value}</div></div>'


def table(title, sub, headers, rows):
    head = "".join("<th>" + h + "</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join("<td>" + str(v) + "</td>" for v in row) + "</tr>"
        for row in rows
    )
    return f'<div class="owl sheet"><div class="title">{title}</div><div class="sub">{sub}</div><div style="overflow:auto;margin-top:14px"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div></div>'


metrics = ["Orders", "GMV", "AOV", "Margin", "Repeat", "OnTime"]


def cell(k, r):
    val = fmt(k, r[k])
    if k == "Margin":
        return f'<b style="color:{color(r[k])}">{val}</b>'
    return val


drill, bridge, trial, simulator, outlook, chat = st.tabs(
    [
        "Explore orders",
        "Margin build-up",
        "Experiment",
        "Store simulator",
        "Forecast",
        "Ask the data",
    ]
)
with drill:
    cols = st.columns(4)
    s = []
    for i, title in enumerate(["City", "Hour band", "Launch week", "Experiment group"]):

        def display(value, i=i):
            if value == "*":
                return ["All cities", "All hours", "All eight weeks", "Both groups"][i]
            if i == 2:
                return "W" + value + " · " + WEEKS[int(value) - 1]
            if i == 1:
                return value + (" · 00–04" if value == "Night" else " · 04–24")
            return LABELS.get(value, value)

        s.append(
            cols[i].selectbox(
                title,
                OPTIONS[i],
                index=int(i == 1),
                format_func=display,
                key="f" + str(i),
            )
        )
    m = get(data, s)
    if not m:
        st.info("No deliveries in this selection. Broaden the filters.")
        st.stop()

    html(
        '<div class="owl tiles">'
        + "".join(
            tile(
                "Repeat among buyers" if k == "Repeat" else NAMES.get(k, k), cell(k, m)
            )
            for k in metrics
        )
        + "</div>"
    )
    n = m["Orders"]
    base = (m["Total"] + m["Stores"]) / n
    html(
        f"""<div class="owl caption">Each order contributes <b>{money(base)}</b> before store costs. After <b>{money(m["Stores"] / n)}</b> per order in fixed costs, the selected orders contribute <b>{money(m["Total"])}</b> in total.</div>"""
    )
    trend = split(data, s, 2)
    if len(trend) == 1:
        trend = split(data, s, "hr")
    hourly = ":" in trend[0][0]
    peak = max(r["Orders"] for _, r in trend)
    bars = ""
    for label, r in trend:
        value = fmt("Orders", r["Orders"])
        bars += f"""<div class="series" title="{label} · {value} orders · {money(r["Margin"])} per order">
        {value if len(trend) <= 8 else ""}<div class="bar" style="height:{96 * r["Orders"] / peak:.1f}px"></div>{label[:2]}</div>"""
    rank = sorted(split(data, s, 0), key=lambda x: -x[1]["Margin"])
    if len(rank) == 1:
        rank = sorted(split(data, s, "store_id"), key=lambda x: -x[1]["Margin"])
    scale = max(abs(r["Margin"]) for _, r in rank) or 1
    lines = ""
    for label, r in rank:
        v = r["Margin"]
        lines += f'<div class="line"><span>{label}</span><div class="track"><div style="background:{color(v)};width:{abs(v) * 100 / scale:.1f}%"></div></div><b style="text-align:right;color:{color(v)}">{money(v)}</b></div>'
    unit = "city" if s[0] == "*" else "store"
    html(f"""<div class="owl deck"><div class="sheet" style="overflow:auto"><div class="title">Orders by {"hour" if hourly else "week"}</div>
    <div class="sub">Hover for contribution per order. {"Hour starting in IST." if hourly else "Select one week for hourly demand."}</div>
    <div class="chart" style="min-width:{len(trend) * 31}px">{bars}</div></div>
    <div class="sheet"><div class="title">Contribution per order by {unit}</div><div class="sub">Bars show size. Red indicates a loss.</div>{lines}</div></div>""")
    modes = {
        "City": 0,
        "Store": "store_id",
        "Hour (IST)": "hr",
        "Week": 2,
        "Day / night": 1,
        "Experiment group": 3,
    }
    dim = st.radio(
        "Break down by", list(modes), horizontal=True, index=int(s[0] != "*")
    )
    keys = metrics + ["Net", "Refund"]
    html(
        table(
            dim + " detail",
            f"{int(m['Repeating']):,} of {int(m['Buyers']):,} buyers ordered twice or more in the selection. Each row recalculates repeat independently.",
            [dim] + [NAMES.get(k, k) for k in keys],
            [[l] + [cell(k, r) for k in keys] for l, r in split(data, s, modes[dim])],
        )
    )
    caption(
        "Night ends at 04:00 IST. On time means within the order’s promise, 15 minutes at night and 10 by day. Totals use unrounded values."
    )


def linked():
    html(
        f'<div class="owl caption">Filters from Explore orders &nbsp; / &nbsp; <b>{scope(s)}</b></div>'
    )


with bridge:
    linked()
    rows = [
        ("Gross GMV", "GMV", 1),
        ("Discounts", "Discount", -1),
        ("Goods margin at 22%", None, 1),
        ("Delivery fees", "Fees", 1),
        ("Net revenue", "Revenue", 1),
        ("Riders", "Riders", -1),
        ("Packaging", "Packaging", -1),
        ("Store costs", "Stores", -1),
        ("Contribution", "Total", 1),
    ]
    vals = [
        (name, m[k] * sign if k else 0.22 * (m["GMV"] - m["Discount"]))
        for name, k, sign in rows
    ]
    html(
        table(
            "From basket to contribution",
            "The cost sheet applies 22% to GMV after promotions. Refunds reduce net GMV separately.",
            ["Component", "Total", "Per order"],
            [[name, money(v), money(v / n)] for name, v in vals],
        )
    )
    caption(
        "Store costs are allocated across the original store-night before filtering. Arm totals include allocated overhead. Use variable contribution for pricing decisions."
    )


def chart(fig, ytitle, height=315):
    fig.update_layout(
        height=height,
        margin={"l": 82, "r": 29, "t": 22, "b": 64},
        paper_bgcolor="white",
        plot_bgcolor="white",
        font={"color": "#183555", "size": 13},
        hovermode="x unified",
        hoverlabel={"bgcolor": "white", "font_color": "#183555"},
        legend={"orientation": "h", "y": -0.36},
        yaxis_title=ytitle,
    )
    fig.update_xaxes(showgrid=False, fixedrange=True, automargin=True)
    fig.update_yaxes(
        automargin=True,
        gridcolor="#e1e8ef",
        zeroline=True,
        zerolinecolor="#556680",
        fixedrange=True,
    )
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


def estimates(title, note, rows, scale=1):
    def line(r):
        p = float(r["p"])
        return (
            [r["metric"]]
            + [f"{scale * float(r[k]):,.3f}" for k in ("control", "free", "delta")]
            + [
                f"{scale * float(r['lo']):,.3f} to {scale * float(r['hi']):,.3f}",
                "&lt;0.001" if p < 0.001 else f"{p:.3f}",
            ]
        )

    html(
        table(
            title,
            note,
            ["Measure", "Control", "Free", "Difference", "95% CI", "p-value"],
            [line(r) for r in rows],
        )
    )


def lead(title, body):
    html(
        f'<div class="owl sheet"><div class="title">{title}</div><div class="sub">{body}</div></div>'
    )


with trial:
    ex = data["experiment"]
    c = data["cohorts"]
    weeks = ex[11:19]
    lead(
        "The waiver lifted demand early. By week eight the gap was near zero.",
        f"All cities · Free delivery ({c['free']:,} assigned) minus ₹25 control ({c['control']:,} assigned), including non-buyers. Vertical bars give individual 95% intervals. These results use the full trial.",
    )
    fig = go.Figure(
        go.Scatter(
            x=[r["metric"] for r in weeks],
            y=[1000 * float(r["delta"]) for r in weeks],
            error_y={
                "type": "data",
                "array": [1000 * (float(r["hi"]) - float(r["delta"])) for r in weeks],
                "color": "#527999",
            },
            line={"color": "#08766c", "width": 3},
            marker={"size": 9},
            hovertemplate="%{y:+.3f} orders per 1,000<extra></extra>",
        )
    )
    chart(fig, "Extra orders per 1,000 assigned")
    estimates(
        "Night orders per 1,000 assigned",
        "Weekly differences use a common population. Week eight had 1,777 free orders and 1,761 paid orders. The groups differ in size.",
        weeks,
        1000,
    )
    html(
        '<div class="owl caption">The weekly effect fell by <b>11.92 orders per 1,000</b> from the first to the second half (95% CI 7.92 to 15.93 fewer). The test compares the two halves within each user.</div>'
    )
    estimates(
        "Did customers come back?",
        "Exploratory results per assigned user. First four rows show percentages and percentage-point differences. Both halves means at least one order in each four-week period. All intervals and p-values are unadjusted.",
        data["habit"],
    )
    caption(
        f"Among {c['buyers']:,} night buyers, {c['repeat']:,} bought at least twice and {c['both_halves']:,} ordered in both halves. The fee waiver remained in place, so persistence after withdrawal is unknown."
    )
    estimates(
        "Eight-week fee experiment",
        "Night measures unless labeled day or all. Currency in ₹. CM includes allocated overhead. Variable CM excludes stores. Orders per buyer conditions on a purchase. Conversion and repeat differences are percentage points.",
        ex[:11],
    )
    caption(
        f"Day orders per user averaged {c['day_buyer']:.3f} for night buyers and {c['day_other']:.3f} for others. Adjusted association {c['adjusted']:+.3f} (95% CI {c['adj_lo']:.3f} to {c['adj_hi']:.3f}). Buyers self-select. See the report for controls and randomization checks."
    )
with simulator:
    lead(
        "Can fewer stores cover their costs?",
        "28-night scenario · Select a city and a fee. Each option scales weeks 5–8 orders and variable contribution per assigned user to the entire city. Explore orders filters do not apply.",
    )
    a, b, e = st.columns(3)
    city = a.selectbox("Pilot city", OPTIONS[0][1:], index=2)
    fee = b.selectbox("Fee policy", ["₹25 · Paid", "₹0 · Free"])
    count = e.selectbox("Open stores", [2, 3, 4])
    row = next(
        r
        for r in data["scenarios"]
        if r["city"] == city
        and r["arm"] == ("control" if "25" in fee else "free_delivery")
    )
    a, b = st.columns(2)
    keep = (
        a.slider("Variable contribution retained (%)", 0, 100, 90, disabled=count == 4)
        / 100
        if count < 4
        else 1.0
    )
    save = (
        b.slider("Closed-store costs avoided (%)", 0, 100, 100) / 100
        if count < 4
        else 0.0
    )
    test = simulate(row, count, keep, save)
    threshold = test["threshold"]
    status = "Covers costs" if test["cm"] >= 0 else "Below break-even"
    html(
        '<div class="owl tiles pilot">'
        + tile("Four-store CM", money(float(row["cm4"])))
        + tile("Scenario CM", money(test["cm"]), f"color:{color(test['cm'])}")
        + tile("Change vs four", money(test["delta"]))
        + tile("Break-even retention", f"{threshold:.1%}")
        + "</div>"
    )
    html(
        f'<div class="owl caption"><b>{status}.</b> {money(float(row["variable"]) * keep)} in retained contribution less {money(test["bill"])} in store costs. '
        + (
            "Even full retention would leave a loss."
            if threshold > 1
            else "Retention refers to variable contribution, which also reflects basket size and routing costs."
        )
        + "</div>"
    )
    if count < 4:
        fig = go.Figure()
        fig.add_scatter(
            x=list(range(101)),
            y=[simulate(row, count, i / 100, save)["cm"] for i in range(101)],
            line_color="#08766c",
            name=f"{count} stores",
            hovertemplate="₹%{y:,.0f}<extra></extra>",
        )
        fig.add_hline(y=float(row["cm4"]), line_dash="dot", line_color="#527999")
        fig.add_scatter(
            x=[keep * 100],
            y=[test["cm"]],
            mode="markers",
            marker={"color": color(test["cm"]), "size": 13},
            name="Selected",
            hovertemplate="₹%{y:,.0f}<extra></extra>",
        )
        fig.update_xaxes(ticksuffix="%", title="Retained")
        chart(fig, "28-night contribution (₹)", 280)
        caption(
            "Dotted line shows the four-store benchmark. Each closed site can save at most ₹64,400 in 28 nights."
        )
    html(
        table(
            "Four-store reference by city",
            f"{fee} · 95% intervals cover sampling uncertainty in mean variable contribution only. Last two columns assume full cost savings.",
            ["City", "Orders", "CM", "95% CI", "3 stores need", "2 stores need"],
            [
                [
                    r["city"],
                    f"{float(r['orders']):,.0f}",
                    money(float(r["cm4"])),
                    money(float(r["lo"])) + " to " + money(float(r["hi"])),
                    f"{float(r['threshold3']):.1%}",
                    f"{float(r['threshold2']):.1%}",
                ]
                for r in data["scenarios"]
                if r["arm"] == row["arm"]
            ],
        )
    )
    caption(
        "A smaller footprint was never randomized. Confirm capacity and avoidable costs first. Proposed pilot limits are a 2 pp decline in on-time delivery and a 0.5 pp rise in refunded GMV share."
    )
with outlook:
    fc = data["forecast"]
    lead(
        "Four-week demand forecast",
        "All cities · Night orders · Existing fee mix · 23 Nov – 20 Dec 2026. The baseline carries the last week forward.",
    )
    fig = go.Figure()
    fig.add_scatter(
        x=WEEKS,
        y=fc["weekly"],
        mode="lines+markers",
        line_color="#183555",
        name="Observed",
    )
    fig.add_scatter(
        x=[WEEKS[-1]] + fc["starts"],
        y=[fc["weekly"][-1]] + [fc["point"]] * 4,
        mode="lines+markers",
        line={"color": "#08766c", "dash": "dash"},
        name="Current mix",
    )
    paid, free = [fc["scenarios"][k]["orders"] for k in ("control", "free_delivery")]
    for name, orders, hue in [("₹25", paid, "#b04130"), ("₹0", free, "#6b53a3")]:
        fig.add_scatter(
            x=fc["starts"],
            y=[orders / 4] * 4,
            mode="lines+markers",
            line={"color": hue, "dash": "dot"},
            name=name,
            hovertemplate="%{y:,.1f}<extra></extra>",
        )
    fig.update_xaxes(nticks=6)
    chart(fig, "Night orders", 350)
    html(
        table(
            "Forecast and fee scenarios",
            "All-paid and all-free paths spread each city’s scaled weeks 5–8 demand evenly over four weeks. Totals use unrounded estimates.",
            ["Week starting", "Current mix", "All ₹25", "All ₹0"],
            [
                [date, f"{fc['point']:,.0f}", f"{paid / 4:,.1f}", f"{free / 4:,.1f}"]
                for date in fc["starts"]
            ]
            + [
                [
                    "Four weeks",
                    f"{4 * fc['point']:,.0f}",
                    f"{paid:,.0f}",
                    f"{free:,.0f}",
                ]
            ],
        )
    )
    caption(
        f"Recent-level sensitivity of {fc['low']:,.0f}–{fc['high']:,.0f} orders in one week assumes independent, stable weeks around the last four weeks’ mean. It is separate from the baseline. Comparing paid with the baseline mixes a price change with a different projection method."
    )
    html(
        table(
            "Backtest against weeks 5–8",
            "The first four weeks train each rule. Only one complete four-week window is available. The last column averages ten overlapping weekly errors across origins 4–7, including this window.",
            [
                "Rule",
                "Predicted",
                "Actual",
                "Signed error",
                "4-week MAE¹",
                "Rolling MAE",
            ],
            [
                [
                    key,
                    f"{v['predicted']:,.0f}",
                    f"{v['actual']:,.0f}",
                    f"{v['error']:+,.0f}",
                    f"{v['weekly_mae']:.2f}",
                    f"{fc['mae'][key]:.2f}",
                ]
                for key in fc["mae"]
                for v in [fc["full_horizon"][key]]
            ],
        )
    )
    caption(
        "¹ Mean absolute weekly error within the sole four-week window. The same observations informed model selection. Performance on a future month is uncertain."
    )
with chat:
    linked()
    caption(
        "A rule-based chat for the published metrics. Questions inherit filters unless you name another scope. Try “Which city has the worst night margin?” or “Week 8 lift”. Lift compares both night groups. Forecasts always cover the whole network."
    )
    caption(
        "Enter Q1 to Q12 for the full business answers, regardless of filters. Try “Who ordered in both halves?” for the network repeat comparison."
    )
    if "history" not in st.session_state:
        st.session_state.history = []
    with st.form("question", clear_on_submit=True):
        q = st.text_input(
            "Ask about orders, margin, AOV, repeat, on-time rate, refunds, lift or forecast",
            max_chars=160,
        )
        sent = st.form_submit_button("Ask")
    if sent and q.strip():
        st.session_state.history = [(q, ask(data, s, q))] + st.session_state.history[:4]
    for prompt, response in st.session_state.history[:5]:
        with st.chat_message("user"):
            st.text(prompt)
        with st.chat_message("assistant"):
            st.text(response)
