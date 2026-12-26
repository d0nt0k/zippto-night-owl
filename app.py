"""Night Owl | Streamlit dashboard for the Zippto delivery experiment."""

import streamlit as st

from model import LABELS, NAMES, OPTIONS, WEEKS, ask, fmt, get, money, read, split

st.set_page_config(
    page_title="Night Owl | Zippto", layout="wide", initial_sidebar_state="collapsed"
)


@st.cache_resource
def cached():
    return read()


data = cached()


def html(content):
    st.markdown(content, unsafe_allow_html=True)


html("""<style>
header[data-testid=stHeader],#MainMenu,footer,[data-testid=stToolbar]{display:none!important}
.stApp{background:#f6f7fa;color:#142945;color-scheme:light}
.stApp [role="tablist"]{
 display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px!important;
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
@media(max-width:650px){.tiles{grid-template-columns:repeat(2,1fr)}.mast{flex-wrap:wrap;padding:18px}.block-container{padding:12px}.sheet{padding:14px}.line{grid-template-columns:80px 1fr 76px}.chart{gap:2px}.series{font-size:10px}}
</style>""")
html("""<div class="owl mast"><div><div class="brand">ZIPPTO &nbsp; / &nbsp; FINANCE &amp; GROWTH</div>
<div class="name">Night Owl</div><div class="sub">28 Sep – 22 Nov 2026 &nbsp; · &nbsp; Delivered orders &nbsp; · &nbsp; IST</div></div>
<a href="https://github.com/d0nt0k/zippto-night-owl/blob/main/output/pdf/Night-Owl.pdf" target="_blank">CFO memo &amp; report</a></div>""")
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
            title, OPTIONS[i], index=int(i == 1), format_func=display, key="f" + str(i)
        )
    )
m = get(data, s)
if not m:
    st.info("No deliveries in this selection. Broaden the filters.")
    st.stop()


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


html(
    '<div class="owl tiles">'
    + "".join(tile(NAMES.get(k, k), cell(k, m)) for k in metrics)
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
drill, bridge, trial, chat = st.tabs(
    ["Explore orders", "Margin build-up", "Experiment & forecast", "Ask the data"]
)
with drill:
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
    st.caption(
        "Night ends at 04:00 IST. On time means within the order’s promise, 15 minutes at night and 10 by day. Totals use unrounded values."
    )
with bridge:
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
    st.caption(
        "Store costs are allocated across the original store-night before filtering. Arm totals include allocated overhead. Use variable contribution for pricing decisions."
    )
with trial:
    st.info(
        "Full experiment and network outlook across both arms and all cities. The filters above apply to the operating metrics only."
    )
    exp = data["experiment"]

    def f(r, k):
        return f"{float(r[k]):.3f}"

    html(
        table(
            "Fee waiver vs ₹25 control",
            "Night outcomes over eight weeks. Differences are free minus control. Conversion is in percentage points.",
            ["Measure", "Control", "Free", "Difference", "95% interval"],
            [
                [
                    r["metric"],
                    f(r, "control"),
                    f(r, "free"),
                    f(r, "delta"),
                    f(r, "lo") + " to " + f(r, "hi"),
                ]
                for r in exp[:8]
            ],
        )
    )
    html(
        table(
            "Does the lift last?",
            "Night orders per assigned user, including zeros.",
            ["Week", "Control", "Free", "Difference", "95% interval"],
            [
                [
                    r["metric"],
                    f(r, "control"),
                    f(r, "free"),
                    f(r, "delta"),
                    f(r, "lo") + " to " + f(r, "hi"),
                ]
                for r in exp[11:19]
            ],
        )
    )
    fc = data["forecast"]
    html(
        table(
            "Four-week demand forecast",
            "Unchanged policy. Last week carried forward. The last four weeks give a separate, illustrative range.",
            ["Week starting", "Night orders", "Recent-level range"],
            [
                [date, f"{fc['point']:,.0f}", f"{fc['low']:,.0f} to {fc['high']:,.0f}"]
                for date in fc["starts"]
            ],
        )
    )
with chat:
    st.caption(
        "A rule-based chat for the published metrics. Questions inherit filters unless you name another scope. Try “Which city has the worst night margin?” or “Day AOV by week”."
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
        st.session_state.history.insert(0, (q, ask(data, s, q)))
    for prompt, response in st.session_state.history[:5]:
        with st.chat_message("user"):
            st.text(prompt)
        with st.chat_message("assistant"):
            st.write(response)
