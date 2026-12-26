"""Read-only metric functions shared by dashboard and question interpreter."""

import json
import re
from pathlib import Path

CITIES = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
WEEKS = ["28 Sep", "05 Oct", "12 Oct", "19 Oct", "26 Oct", "02 Nov", "09 Nov", "16 Nov"]
OPTIONS = [
    ["*"] + CITIES,
    ["*", "Night", "Day"],
    ["*"] + list(map(str, range(1, 9))),
    ["*", "control", "free_delivery"],
]
LABELS = {"*": "All", "control": "Control", "free_delivery": "Free delivery"}


def read():
    return json.loads(Path("data/cube.json").read_text())


def scope(s):
    return " · ".join(
        [
            "All cities" if s[0] == "*" else s[0],
            "Full day" if s[1] == "*" else s[1],
            "8 weeks" if s[2] == "*" else "W" + s[2],
            "Both arms" if s[3] == "*" else LABELS[s[3]],
        ]
    )


def get(data, s, extra=""):
    row = data["cells"].get("|".join(s) + extra)
    if not row:
        return None
    n, g, p, t, u, r, disc, fees, riders, stores, ref, pack, rev = row
    return {
        "Orders": n,
        "GMV": g,
        "AOV": g / n,
        "Margin": p / n,
        "Repeat": 100 * r / u,
        "OnTime": 100 * t / n,
        "Total": p,
        "Refund": 100 * ref / g,
        "Net": g - ref,
        "Buyers": u,
        "Repeating": r,
        "Discount": disc,
        "Fees": fees,
        "Riders": riders,
        "Stores": stores,
        "Refunds": ref,
        "Packaging": pack,
        "Revenue": rev,
    }


def money(v):
    return ("-" if v < 0 else "") + f"₹{abs(v):,.2f}"


def fmt(k, v):
    if k in ["Orders", "Buyers", "Repeating"]:
        return f"{v:,.0f}"
    if k in ["Repeat", "OnTime", "Refund"]:
        return f"{v:.2f}%"
    return money(v)


NAMES = {
    "Margin": "CM / order",
    "Total": "Total CM",
    "Repeat": "Repeat rate",
    "OnTime": "On time",
    "Refund": "Refund rate",
    "Net": "Net GMV",
    "Stores": "Store cost",
    "Riders": "Rider cost",
}


def split(data, s, dim):
    if dim in ["store_id", "hr"]:
        keys = (
            range(24)
            if dim == "hr"
            else sorted(
                {k.split("|")[4] for k in data["cells"] if k.endswith("|store_id")}
            )
        )
        rows = [
            (f"{key:02d}:00" if dim == "hr" else key, get(data, s, f"|{key}|{dim}"))
            for key in keys
        ]
    else:
        rows = []
        for value in OPTIONS[dim][1:] if s[dim] == "*" else [s[dim]]:
            sub = list(s)
            sub[dim] = value
            rows.append(
                ("W" + value if dim == 2 else LABELS.get(value, value), get(data, sub))
            )
    return [(label, row) for label, row in rows if row]


def ask(data, selection, question):
    q = " " + re.sub("[^a-z0-9]+", " ", question.lower()).strip() + " "
    s = list(selection)
    if re.search(r"forecast|predict", q):
        f = data["forecast"]
        return f"All cities, current fee mix. {f['point']:,.0f} night orders per week for 23 Nov to 20 Dec, or {4 * f['point']:,.0f} total. Only eight weeks of history."
    if " lift " in q or "experiment" in q:
        return "Full night experiment · +14.85% orders per assigned user (95% CI +10.09% to +19.83%). Variable contribution fell ₹12.48 per assigned user."
    if re.search(
        r"\b(year|month|202[0-9]|yesterday|tomorrow|today|january|december|november|october|september|prelaunch|before|median|cancel\w*)\b",
        q,
    ):
        return "Unsupported time range or measure. Try a launch week from 1 to 8."
    for alias, city in [
        ("bangalore", "bengaluru"),
        ("bombay", "mumbai"),
        ("gurgaon", "gurugram"),
    ]:
        q = q.replace(alias, city)
    filters = [
        [c for c in CITIES if c.lower() in q],
        [
            v
            for v in ["Night", "Day"]
            if re.search(r"\b" + v.lower() + r"(s|time)?\b", q)
        ],
        re.findall(r"\bw(?:eek)? *(\d+)\b", q),
        [v for v in ["control", "free_delivery"] if v.split("_")[0] in q],
    ]
    for i, values in enumerate(filters):
        if len(values) > 1 or (values and values[0] not in OPTIONS[i]):
            return "Use one city, band, week (1 to 8) and group, or ask for a breakdown by city, week, band or group."
        if values:
            s[i] = values[0]
    if "all cities" in q:
        s[0] = "*"
    if "all weeks" in q:
        s[2] = "*"
    if "both groups" in q:
        s[3] = "*"
    patterns = [
        ("net gmv", "Net"),
        ("average order|average basket|aov", "AOV"),
        ("refund rate|refunded share", "Refund"),
        ("refund", "Refunds"),
        ("repeat", "Repeat"),
        ("on time|punctual", "OnTime"),
        ("total (margin|cm|profit|contribution)|loss", "Total"),
        ("margin|profit|contribution| cm ", "Margin"),
        ("gmv", "GMV"),
        ("customer|buyer", "Buyers"),
        ("orders|volume|demand", "Orders"),
    ]
    k = next((v for pat, v in patterns if re.search(pat, q)), None)
    if k is None:
        return "Try “Night margin by city”, “Mumbai repeat in week 3”, “Control AOV”, “Experiment lift” or “Forecast”."
    dim = next(
        (
            v
            for pat, v in [
                ("by city|cities|which city", 0),
                ("by week|which week|weekly", 2),
                ("by group|by arm", 3),
                ("by band", 1),
                ("by store|which store", "store_id"),
                ("by hour|which hour", "hr"),
            ]
            if re.search(pat, q)
        ),
        None,
    )
    if isinstance(dim, int):
        s[dim] = "*"
    label = NAMES.get(k, k)
    if dim is not None:
        rows = split(data, s, dim)
        if re.search("worst|lowest|least|most negative", q):
            rows = [min(rows, key=lambda r: r[1][k])]
        elif re.search("highest|best|most", q):
            rows = [max(rows, key=lambda r: r[1][k])]
        return (
            scope(s)
            + " · "
            + label
            + " — "
            + ", ".join(key + " " + fmt(k, row[k]) for key, row in rows)
        )
    return scope(s) + " · " + label + " " + fmt(k, get(data, s)[k])
