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
    n, g, p, t, u, r, disc, fees, riders, stores, ref, pack, rev, returned = row
    return {
        "Orders": n,
        "RefundCount": returned,
        "Timely": t,
        "Assigned": data["assigned"][s[0] + "|" + s[3]],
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
    if k in ["Orders", "Buyers", "Repeating", "Timely", "RefundCount", "Assigned"]:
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


# Read only the released aggregates. A rate always travels with its denominator.
RATIOS = {
    "AOV": ("GMV", "Orders", "AOV"),
    "Margin": ("Total", "Orders", "CM / order"),
    "Repeat": ("Repeating", "Buyers", "Repeat among buyers"),
    "OnTime": ("Timely", "Orders", "On time"),
    "AverageRefund": ("Refunds", "RefundCount", "Average per refunded delivery"),
    "FeePerOrder": ("Fees", "Orders", "Delivery fee per order"),
    "RefundIncidence": ("RefundCount", "Orders", "Share of orders refunded"),
    "DiscountRate": ("Discount", "GMV", "Discounts as a share of gross GMV"),
    "DiscountPerOrder": ("Discount", "Orders", "Discount per order"),
    "NetAOV": ("Net", "Orders", "Net GMV per order"),
    "VariablePerOrder": ("Variable", "Orders", "Variable CM / order"),
    "VariablePerUser": ("Variable", "Assigned", "Variable CM / assigned user"),
    "Refund": ("Refunds", "GMV", "Refunded GMV share"),
    "Conversion": ("Buyers", "Assigned", "Conversion"),
    "RepeatAssigned": ("Repeating", "Assigned", "Repeat among assigned"),
    "Frequency": ("Orders", "Assigned", "Orders / assigned user"),
    "PerBuyer": ("Orders", "Buyers", "Orders / buyer"),
    "PerUserCM": ("Total", "Assigned", "CM / assigned user"),
}
NAMES.update(
    GMV="Gross GMV",
    Discount="Discount amount",
    RefundCount="Refunded orders",
    Timely="On-time orders",
    Refunds="Refund amount",
    Repeating="Repeat buyers",
    Fees="Delivery fees",
    Variable="Variable CM",
)
HELP = "Try one measure, such as “Night share by city”, “Week 8 lift” or “Day AOV by week”."
CITY_HELP = "Supported cities are Bengaluru, Mumbai, Gurugram and Hyderabad. Please use one of them or ask by city."
LIMIT = "Use one city, one band, one group and one launch week (1 to 8), or ask for a breakdown."
# Restricted vocabulary prevents silently ignoring unsupported qualifiers or places.
WORDS = (
    set(
        """a an are all amount assigned at average arm arms app basket band before biggest both break breakdown broken buyer buyers by came can city cities compare contribution control conversion cost costs count cm customer customers day days daytime delivery deliveries delivered did difference discount discounts do does during each eight experiment fee fees first forecast for free from full get give gmv gross group groups had has have highest how hour hours i in include is it launch largest last least lift loss losses lost lose lowest many margin margins me money most much negative net night nights nighttime number of on one order orders over paid per percent percentage placed please predict profit profits profitable punctual rate rates refund refunded refunds repeat repeating revenue rider riders share show since smallest store stores the time to total up user users value variable volume vs was we week weekly weeks were what which who worst best zippto demand and when late my with about across overall compared biggest increase buyer buying made positive conversion converted highest lower higher lowest data summary network change timely""".split()  # noqa: SIM905
    )
    | {c.lower() for c in CITIES}
    | {"aov", "gmv", "cm", "halves", "two", "or", "more", "ordered", "there"}
)


def _lift(data, s):
    arms = []
    for group in ["control", "free_delivery"]:
        m = get(data, [s[0], "Night", s[2], group])
        arms.append((m["Orders"], m["Assigned"]))
    (nc, ac), (nf, af) = arms
    if not nc:
        return "Lift is undefined with zero control orders."
    value = 100 * ((nf / af) / (nc / ac) - 1)
    detail = f"Free {nf:,.0f}/{af:,.0f} vs control {nc:,.0f}/{ac:,.0f} orders per assigned user."
    if s[0] == "*" and s[2] == "*":
        c = data["cohorts"]
        detail += f" 95% CI {c['lift_lo']:+.2f}% to {c['lift_hi']:+.2f}%."
    return f"{scope(s)} · Order lift {value:+.2f}%. {detail}"


def ask(data, selection, question, plot=None):
    """Return the scoped answer. Optionally fill the chart from the same numeric rows."""
    if plot is not None:
        plot.clear()
    question = re.sub(r"(?i)\bwhat['’]s\b", "what is", question)
    q = " ".join(re.findall(r"[a-z0-9]+", question.lower().replace("%", " percent ")))
    q = re.sub(r"\b(difference|comparison) between\b", "compare", q)
    q = re.sub(r"\bmore than once\b", "repeat", q)
    q = re.sub(r"\b(our|purchases?)\b", "", q)
    q = " ".join(q.split())
    q = re.sub(r"\bover time\b", "by week", q)
    q = re.sub(
        r"\b(percentage|percent) of (the )?orders (were |are |got )?refunded\b",
        "refunded orders percentage",
        q,
    )
    q = re.sub(r"\bactive (customers?|users?)\b", "buyer", q)
    q = re.sub(r"\blosing\b", "lost", q)
    q = (
        re.sub(r"\b(total |gross )?order value\b", "gmv", q)
        if "average order value" not in q
        else q
    )
    reference = re.fullmatch(r"(?:q|question|answer) *(\d+)", q)
    if reference:
        num = int(reference.group(1))
        if not 1 <= num <= 12:
            return "Use Q1 to Q12 for a full-scope business answer."
        result = data["answers"][num - 1]
        detail = {
            3: "29,343 night / 173,726 total orders.",
            5: "Within each delivery promise, 15 minutes at night and 10 by day.",
            6: "Contribution divided by 29,343 night or 144,383 day deliveries.",
            8: "7,687 repeat buyers / 8,968 night buyers.",
            9: "Refunded GMV divided by gross GMV.",
            10: "3,461 of these copies were non-test deliveries.",
            12: "Free 15,754 / 21,098 assigned. Control 13,589 / 20,902 assigned.",
        }.get(num, "")
        period = "All 16 weeks" if num in (1, 10, 11) else "Since launch"
        return f"Q{num} · {period} · All cities and groups · {result['title']}\n{result['answer']}\n{detail}".strip()
    q = re.sub(r"\bper (night|day) order\b", r"\1 per order", q)
    q = re.sub(r"\b(4|four) week (demand )?forecast\b", "forecast", q)
    q = q.replace(
        "orders are there after cleaning all 16 weeks", "orders after cleaning"
    )
    for word, alias in [
        ("bangalore", "bengaluru"),
        ("blr", "bengaluru"),
        ("bombay", "mumbai"),
        ("gurgaon", "gurugram"),
        ("hyd", "hyderabad"),
        ("wks", "weeks"),
        ("wk", "week"),
    ]:
        q = re.sub(r"\b" + word + r"\b", alias, q)
    if re.search(r"\b(duplicate|duplicates|utc|cleaning|cleaned|16 weeks)\b", q):
        if re.search(r"\b(night|day|free|control|week|by)\b", q) or any(
            c.lower() in q for c in CITIES
        ):
            return "Cleaning counts cover the entire 16-week ledger only."
        a = data["audit"]
        if re.fullmatch(
            r"(how many |what is the |number of )?(duplicate (order )?(rows|orders)|duplicates)( did you remove| were removed)?",
            q,
        ):
            return f"Full ledger · {a['raw'] - a['events']:,} duplicate rows removed."
        if re.fullmatch(
            r"(how many )?(raw )?(rows (have timestamps (stamped )?in |in |are )?)?utc( rows| timestamps)?",
            q,
        ):
            return f"Full ledger · {a['utc']:,} UTC rows."
        if re.fullmatch(
            r"(how many )?(cleaned |delivered )*orders (after cleaning|over 16 weeks|in 16 weeks)",
            q,
        ):
            return f"All 16 weeks · {a['delivered']:,} cleaned deliveries."
        return HELP
    q = re.sub(r"\bversus\b", "vs", q)
    q = re.sub(r"\b(?:groups?|arms?) comparison\b", "by arm", q)
    weeks = re.findall(r"\bw(?:eek)? *(\d+)\b", q)
    q = re.sub(r"\bw(?:eek)? *\d+\b", "week", q)

    def has(pattern):
        return bool(re.search(r"\b(?:" + pattern + r")\b", q))

    if has("two weeks|last weeks|first weeks|more weeks") and not has(
        "two or more weeks"
    ):
        return LIMIT
    if has("first week"):
        weeks.append("1")
    if has("last week"):
        weeks.append("8")
    if has("am|pm|between|yesterday|today|month|median|cancelled|quarter") or re.search(
        r"\d", q
    ):
        return "Use launch week 1 to 8 or ask for a breakdown by hour. Other time ranges are unsupported."
    if set(q.split()) - WORDS:
        if has("weeks|hours|days"):
            return LIMIT
        return CITY_HELP if has("in|for|city|night|day|orders|aov|gmv|margin") else HELP
    bands = [band for band in ["Night", "Day"] if has(band.lower() + "(s|time)?")]
    arms = [
        arm
        for arm, match in [("control", "control|paid"), ("free_delivery", "free")]
        if has(match)
    ]
    cities = [c for c in CITIES if has(c.lower())]
    s = list(selection)
    dims = [
        d
        for pat, d in [
            ("by city|which city|across cities", 0),
            ("by week|which week|weekly", 2),
            ("by group|by arm|by experiment group", 3),
            ("by band", 1),
            ("by store|which store", "store_id"),
            ("by hour|which hour", "hr"),
        ]
        if has(pat)
    ]
    if len(dims) > 1:
        return "Choose a single breakdown, for example by city or by week."
    dim = dims[0] if dims else None
    requested = [cities, bands, weeks, arms]
    multiple = [i for i, items in enumerate(requested) if len(items) > 1]
    comparison = None
    if multiple:
        if (
            len(multiple) > 1
            or dim is not None
            or not has("vs|compare|compared|difference|and")
        ):
            return LIMIT
        dim = multiple[0]
        comparison = requested[dim]
        if (
            len(set(comparison)) != 2
            or len(comparison) != 2
            or not set(comparison) <= set(OPTIONS[dim][1:])
        ):
            return LIMIT
        if has("lift|forecast|predict|change|increase|late"):
            return HELP
        if (
            has("and")
            and sum(
                has(pattern)
                for pattern in [
                    "gmv|aov",
                    "refunds?|refunded",
                    "margin|cm|profit|loss",
                    "repeat",
                    "on time",
                    "discounts?",
                    "fees?|revenue",
                ]
            )
            > 1
        ):
            return HELP
        q = re.sub(r"\b(and|vs|compare|compared|difference)\b", " ", q)
        requested[dim] = []
    for i, values in enumerate(requested):
        if len(values) > 1 or (values and (values[0] not in OPTIONS[i] or i == dim)):
            return LIMIT
        if values:
            s[i] = values[0]
    for i, pattern in enumerate(
        [
            "all cities",
            "all hours|full day",
            "all weeks|eight weeks|since launch|full experiment|overall",
            "both groups|both arms",
        ]
    ):
        if has(pattern):
            if [cities, bands, weeks, arms][i] and i != 1:
                return LIMIT
            s[i] = "*"
    if isinstance(dim, int):
        s[dim] = "*"
    if has("and|vs|compare|compared|difference|change|increase|late") or (
        has("weeks?|weekly")
        and not weeks
        and dim != 2
        and not has("all weeks|eight weeks|two or more weeks")
    ):
        return HELP
    if has("both halves|two or more weeks"):
        if (
            cities
            or arms
            or weeks
            or dim is not None
            or has("day|gmv|margin|cost|aov|refund|profit|lift")
        ):
            return "Persistence comparisons cover the full night experiment only."
        h = data["habit"][2 if has("both halves") else 1]
        c = data["cohorts"]
        return (
            f"Full night experiment · {h['metric']} · "
            f"Free {float(h['free']):.2f}% of {c['free']:,} vs control {float(h['control']):.2f}% of {c['control']:,} assigned. "
            f"Difference {float(h['delta']):+.2f} pp (95% CI {float(h['lo']):+.2f} to {float(h['hi']):+.2f})."
        )
    if has("forecast|predict"):
        if (
            weeks
            or dim is not None
            or has(
                "day|daytime|cm|margin|gmv|aov|refund|profit|lift|costs?|repeat|revenue|buyer|users|conversion|on time"
            )
        ):
            return "The forecast covers network night orders. Try “Paid forecast” or “Forecast”."
        f = data["forecast"]
        if cities:
            city = cities[0]
            r = next(v for v in f["planning"]["city"] if v["city"] == city)
            if "free_delivery" in arms:
                return "City forecasts support current mix or paid service. Try “Mumbai paid forecast”."
            paid = "control" in arms
            return f"{city} · Night · {'₹25 scenario' if paid else 'current mix'} · 23 Nov to 20 Dec · {r['paid_late' if paid else 'current']:,.0f} orders with four stores."
        if arms:
            r = f["scenarios"][arms[0]]
            policy = "₹25" if arms[0] == "control" else "₹0"
            return f"All cities · Night · {policy} scenario. {r['orders']:,.0f} orders across 23 Nov to 20 Dec. Based on weeks 5–8 at the current footprint."
        return f"All cities · Night · current fee mix. {f['point']:,.0f} orders per week for 23 Nov to 20 Dec, or {4 * f['point']:,.0f} total. Only eight weeks of history."
    if has("lift") or q in ("experiment", "experiment summary", "full experiment"):
        if (
            "control" in arms
            or has(
                "day|daytime|aov|gmv|cm|profit|loss|margin|refund|repeat|conversion|revenue|cost|buyer|buyers|on time"
            )
            or dim not in (None, 2, 0)
        ):
            return "Lift compares night orders per assigned user across both groups. Try “Week 8 lift”."
        s[1], s[3] = "Night", "*"
        if dim is None:
            return _lift(data, s)
        output = []
        values = []
        labels = []
        for v in OPTIONS[dim][1:]:
            sub = s.copy()
            sub[dim] = v
            output.append(_lift(data, sub))
            c, f = [get(data, [sub[0], "Night", sub[2], arm]) for arm in OPTIONS[3][1:]]
            values.append(
                100
                * ((f["Orders"] / f["Assigned"]) / (c["Orders"] / c["Assigned"]) - 1)
            )
            labels.append("W" + v if dim == 2 else v)
        if plot is not None:
            plot.update(
                labels=labels,
                values=values,
                title="Lift in orders per assigned user (%)",
                trend=dim == 2,
            )
        return "\n".join(output)
    if has(
        "and|vs|compare|difference|change|increase|before|hour|hours|store|stores"
    ) and not (dim in ("store_id", "hr") or has("all hours|store costs?|before store")):
        return HELP
    qty = has("how many|number of|count|orders were|orders are")
    rate = has("rates?|share|percent|percentage")
    peruser = has("per (assigned )?(user|customer)s?")
    perorder = has("per order")
    # Determine the intended numerator first. A count has a different ranking from a rate.
    if (
        sum(
            has(k)
            for k in [
                "refunds?|refunded",
                "discounts?",
                "repeat|repeating",
                "on time|punctual|timely",
                "conversion|converted",
                "margin|cm|profit|contribution|loss|lost",
            ]
        )
        > 1
    ):
        return HELP
    if has("refunds?|refunded"):
        if has("aov|net|per order|buyers?|customers?|users?"):
            return HELP
        if has("average"):
            if rate or dim is not None:
                return HELP
            if not get(data, s)["RefundCount"]:
                return "No refunded orders in this selection."
            key = "AverageRefund"
        elif rate:
            key = (
                "RefundIncidence"
                if has(
                    "refunded orders?|orders? (were |are )?refunded|of orders|order refund|orders? with refunds?"
                )
                and not has("gmv")
                else "Refund"
            )
        elif has("gmv|amount"):
            key = "Refunds"
        else:
            key = (
                "RefundCount"
                if qty or has("refunded orders?|orders? with refunds?")
                else "Refunds"
            )
    elif has("discounts?"):
        if has("orders with|how many|number of|count"):
            return HELP
        key = (
            "DiscountRate"
            if rate
            else "DiscountPerOrder"
            if perorder or has("average")
            else "Discount"
        )
    elif has("repeat|repeating"):
        if has("gmv|aov|orders from|orders are from|orders by|repeat orders"):
            return HELP
        key = (
            "Repeating"
            if not rate and (qty or has("buyers?|customers?|users?"))
            else "RepeatAssigned"
            if has("assigned")
            else "Repeat"
        )
    elif has("on time|punctual|timely"):
        key = "Timely" if qty and not rate else "OnTime"
    elif has("conversion|converted") or (
        rate
        and has("customers?|users?")
        and has("ordered|placed")
        and not has("gmv|margin|profit|net")
    ):
        key = "Conversion"
    elif rate:
        if (
            not bands
            or has("gmv|cm|profit|margin|buyer|buyers|users|customers")
            or dim in [1, "hr", "store_id"]
            or not has("orders?|night share|day share")
        ):
            return "Specify night or day share of orders by city, week or group."
        key = "Share"
    elif has(
        "margin|margins|profit|profits|loss|losses|lose|lost|cm|contribution|profitable"
    ):
        if has("gmv|aov"):
            return HELP
        if has("variable|before store"):
            key = (
                "VariablePerOrder"
                if perorder
                else "VariablePerUser"
                if peruser
                else "Variable"
            )
        else:
            key = (
                "PerUserCM"
                if peruser
                else "Margin"
                if perorder
                else "Total"
                if has("total|loss|losses|lost|lose|how much")
                else "Margin"
            )
    elif has("per buyer") and has("orders?") and not has("gmv|aov|fees?|revenue"):
        key = "PerBuyer"
    elif has("aov|average order|average basket|average gmv|gmv per order"):
        key = "NetAOV" if has("net") else "AOV"
    elif has("gmv"):
        key = "Net" if has("net") else "GMV"
    elif has("revenue"):
        key = "Revenue"
    elif has("delivery fees?|fees"):
        key = "FeePerOrder" if perorder or has("average") else "Fees"
    elif has("store costs?"):
        key = "Stores"
    elif has("rider costs?"):
        key = "Riders"
    elif has("cost|costs|rate|per order|average"):
        return HELP
    elif peruser and has("orders?|demand|volume"):
        key = "Frequency"
    elif peruser:
        return HELP
    elif has("assigned"):
        key = "Assigned"
    elif has("customers?|buyers?|users?"):
        key = "Buyers"
    elif has("orders?|demand|volume"):
        key = "Orders"
    else:
        return HELP
    if has("per buyer") and key != "PerBuyer":
        return HELP
    if peruser and key not in (
        "Frequency",
        "PerUserCM",
        "VariablePerUser",
        "RepeatAssigned",
    ):
        return HELP
    if perorder and key not in (
        "Margin",
        "AOV",
        "NetAOV",
        "VariablePerOrder",
        "DiscountPerOrder",
        "FeePerOrder",
    ):
        return HELP
    if dim in ("store_id", "hr") and key in (
        "Assigned",
        "Frequency",
        "PerUserCM",
        "VariablePerUser",
        "RepeatAssigned",
        "Conversion",
    ):
        return (
            "Assignments are available by city and arm. Choose one of these breakdowns."
        )

    def value(row, sub):
        if key == "Share":
            total = get(data, [sub[0], "*", sub[2], sub[3]])["Orders"]
            return (
                100 * row["Orders"] / total,
                f"{100 * row['Orders'] / total:.2f}% ({row['Orders']:,.0f} / {total:,.0f} orders)",
            )
        if key.startswith("Variable"):
            row["Variable"] = row["Total"] + row["Stores"]
        if key not in RATIOS:
            return row[key], fmt(key, row[key])
        num, den, _ = RATIOS[key]
        v = row[num] / row[den]
        if key in (
            "AOV",
            "NetAOV",
            "DiscountPerOrder",
            "FeePerOrder",
            "AverageRefund",
            "VariablePerOrder",
            "VariablePerUser",
            "Margin",
            "PerUserCM",
        ):
            result = money(v)
        elif key in ("Frequency", "PerBuyer"):
            result = f"{v:.5f}"
        else:
            result = f"{100 * v:.2f}%"
        denominator = {"RefundCount": "refunded deliveries", "GMV": "GMV"}.get(
            den, den.lower()
        )
        return (
            v,
            f"{result} ({fmt(num, row[num])} / {fmt(den, row[den])} {denominator})",
        )

    label = (
        RATIOS[key][2]
        if key in RATIOS
        else NAMES.get(key, "Order share" if key == "Share" else key)
    )
    if dim is None:
        return f"{scope(s)} · {label} {value(get(data, s), s)[1]}"
    percent = key in {
        "Repeat",
        "RepeatAssigned",
        "Conversion",
        "Refund",
        "RefundIncidence",
        "DiscountRate",
        "OnTime",
        "Share",
    }
    counts = {"Buyers", "Orders", "Repeating", "Assigned", "RefundCount", "Timely"}
    unit = (
        " (%)"
        if percent
        else ""
        if key in counts or key in ("PerBuyer", "Frequency")
        else " (₹)"
    )
    pairs = []
    for name, row in split(data, s, dim):
        sub = s.copy()
        if isinstance(dim, int):
            sub[dim] = next(
                v
                for v in OPTIONS[dim][1:]
                if ("W" + v if dim == 2 else LABELS.get(v, v)) == name
            )
            if comparison and sub[dim] not in comparison:
                continue
        v, text = value(row, sub)
        pairs.append((v * 100 if percent and key != "Share" else v, name, text))
    if plot is not None:
        plot.update(
            labels=[p[1] for p in pairs],
            values=[p[0] for p in pairs],
            title=label + unit,
            trend=dim == 2 and not comparison,
        )
    prefix = scope(s).split(" · ")
    if isinstance(dim, int):
        prefix[dim] = ["By city", "By band", "By week", "By group"][dim]
    if dim == 0 and not comparison:
        prefix[0] = "All cities"
    header = " · ".join(prefix)
    difference = ""
    if comparison:
        (v0, n0, _), (v1, n1, _) = pairs
        delta = v1 - v0
        amount = (
            f"{delta:+.3f} pp"
            if percent
            else f"{delta:+,.0f}"
            if key in counts
            else f"{delta:+.5f}"
            if key in ("PerBuyer", "Frequency")
            else ("+" if delta > 0 else "") + money(delta)
        )
        difference = f" · {n1} minus {n0} {amount}"
    if has("worst|best") and key in {
        "Refund",
        "RefundIncidence",
        "RefundCount",
        "Refunds",
    }:
        pairs = [max(pairs) if has("worst") else min(pairs)]
    elif has("worst|lowest|least|most negative|smallest|biggest loss|largest loss") or (
        has("biggest|largest|most") and has("loss|losses|lost|lose")
    ):
        pairs = [min(pairs)]
    elif has("highest|best|most|largest|biggest"):
        pairs = [max(pairs)]
    return (
        header
        + " · "
        + label
        + " — "
        + ", ".join(n + " " + t for _, n, t in pairs)
        + difference
    )
