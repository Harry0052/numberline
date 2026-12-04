#!/usr/bin/env python3
"""Create source-spanned claims and the first-screen finding from pinned WDI cells."""

from decimal import Decimal, ROUND_HALF_UP, localcontext
import hashlib
import html
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
USD, LCU = "NY.GDP.MKTP.CD", "NY.GDP.MKTP.CN"
UEM, POP, URB = "SL.UEM.TOTL.ZS", "SP.POP.TOTL", "SP.URB.TOTL.IN.ZS"
RATE = "PA.NUS.FCRF"
DEFAULT_YEAR = "2023"
FINDING_ID = "WDI-01"


def load(name):
    return json.loads((ROOT / "examples/wdi" / name).read_text(encoding="utf-8"))


def change(start, end):
    with localcontext() as ctx:
        ctx.prec = 60
        exact = (Decimal(end) - Decimal(start)) / Decimal(start) * Decimal(100)
    shown = exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return format(exact, "f"), format(shown, "f")


def grouped(value):
    negative = value.startswith("-")
    text = value[1:] if negative else value
    whole, frac = text.split(".", 1) if "." in text else (text, None)
    parts = []
    while whole:
        parts.append(whole[-3:])
        whole = whole[:-3]
    body = ",".join(reversed(parts))
    if frac is not None:
        body += "." + frac
    return f"-{body}" if negative else body


def pretty_percent(shown):
    number = Decimal(shown)
    sign = "−" if number < 0 else "+"
    return f"{sign}{format(abs(number), 'f')}%"


def item(dataset, code, year=DEFAULT_YEAR, *, population, lcu_currency, reexpress=False, omit=None):
    value = dataset["series"][code]["values"][year]
    start, end = f"{year}-01-01", f"{year}-12-31"
    unit, currency, numerator, denominator = {
        USD: ("money", "USD", None, None),
        LCU: ("money", lcu_currency, None, None),
        POP: ("count", None, None, None),
        UEM: ("percent", None, "unemployed people", "total labor force"),
        URB: ("percent", None, "urban residents", "total population"),
    }[code]
    if code == POP:
        start = end = f"{year}-07-01"
    label = currency or {"count": "people", "percent": "%"}[unit]
    if reexpress:
        if unit != "percent":
            raise ValueError("only percent has an alternate exact scale in this set")
        value = format(Decimal(value) / 100, "f")
        unit, label = "proportion", "proportion"
    annotation = dict(
        value=value, unit=unit, currency=currency, periodStart=start, periodEnd=end,
        numerator=numerator, denominator=denominator, populationKey=population)
    if omit is not None:
        annotation[omit] = None
    title = f"{dataset['series'][code]['name']} · {population} · {year}"
    return title, f"{title}: {value} {label}", annotation, dataset["series"][code]["url"]


def finding_record(egypt):
    usd = egypt["series"][USD]["values"]
    lcu = egypt["series"][LCU]["values"]
    rate = egypt["series"][RATE]["values"]
    usd_exact, usd_shown = change(usd["2022"], usd["2023"])
    lcu_exact, lcu_shown = change(lcu["2022"], lcu["2023"])
    rate_exact, rate_shown = change(rate["2022"], rate["2023"])
    with localcontext() as ctx:
        ctx.prec = 60
        gap_exact = Decimal(lcu_exact) - Decimal(usd_exact)
    gap_shown = format(gap_exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")
    return {
        "comparisonId": FINDING_ID,
        "economyCode": egypt["economyCode"],
        "economyName": egypt["economyName"],
        "wdiYears": ["2022", "2023"],
        "rounding": "half up, 2 decimal places; source levels are not rounded",
        "exchangeRateApplied": False,
        "changes": {
            USD: {"from": usd["2022"], "to": usd["2023"], "exactPercent": usd_exact, "shownPercent": usd_shown},
            LCU: {"from": lcu["2022"], "to": lcu["2023"], "exactPercent": lcu_exact, "shownPercent": lcu_shown},
            RATE: {"from": rate["2022"], "to": rate["2023"], "exactPercent": rate_exact, "shownPercent": rate_shown},
        },
        "gapPercentagePoints": {"exact": format(gap_exact, "f"), "shown": gap_shown},
        "license": egypt["license"],
        "providerUpdated": egypt["series"][USD]["providerUpdated"],
        "pinnedCells": sum(len(series["values"]) for series in egypt["series"].values()),
    }


def finding_html(egypt, record):
    usd = record["changes"][USD]
    lcu = record["changes"][LCU]
    rate = record["changes"][RATE]
    gap = record["gapPercentagePoints"]["shown"]
    return f"""
    <p class="eyebrow">World Bank WDI · {html.escape(egypt["economyName"])} · year codes 2022–2023</p>
    <h1 id="headline">The same GDP, two directions.</h1>
    <p class="lede">From WDI year 2022 to 2023, Egypt’s GDP moved <strong>{pretty_percent(usd["shownPercent"])}</strong> in current US dollars and <strong>{pretty_percent(lcu["shownPercent"])}</strong> in current local currency. The signs are opposite. The levels are {gap} percentage points apart. NumberLine does not subtract them.</p>
    <div class="pair">
      <article class="stat down">
        <p class="kicker">Current US dollars</p>
        <p class="num">{pretty_percent(usd["shownPercent"])}</p>
        <p class="exact">{grouped(usd["from"])} → {grouped(usd["to"])}</p>
        <p class="series"><a href="{html.escape(egypt["series"][USD]["url"])}">NY.GDP.MKTP.CD</a></p>
      </article>
      <article class="stat up">
        <p class="kicker">Current local currency</p>
        <p class="num">{pretty_percent(lcu["shownPercent"])}</p>
        <p class="exact">{grouped(lcu["from"])} → {grouped(lcu["to"])}</p>
        <p class="series"><a href="{html.escape(egypt["series"][LCU]["url"])}">NY.GDP.MKTP.CN</a></p>
      </article>
      <p class="delta">{gap} percentage points apart</p>
    </div>
    <p class="engine" id="engine-verdict"><!--VERDICT--></p>
    <p class="fx">Official exchange rate, not applied: {html.escape(rate["from"])} → {html.escape(rate["to"])} local currency units per US dollar ({pretty_percent(rate["shownPercent"])}). <a href="{html.escape(egypt["series"][RATE]["url"])}">PA.NUS.FCRF</a>, IMF International Financial Statistics as republished in WDI.</p>
    <p class="source">Source: The World Bank, World Development Indicators, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Provider update {html.escape(record["providerUpdated"])}. {record["pinnedCells"]} Egypt cells are pinned in <a href="egypt.json">egypt.json</a>. Germany’s separate 40-cell extract is in the repository snapshot. Percents are half-up to two decimals; the levels above are the source strings.</p>
    <p class="note">Egypt’s national accounts use a fiscal year ending 30 June. These year codes are the World Bank’s labels; this page does not remap them onto calendar dates. The country note also records a constant-price reference year of 2022. The two GDP series here are the current-price indicators.</p>
"""


def write_site(target, germany, egypt):
    population = egypt["economyName"]
    pairs = [
        ("Egypt GDP in two currencies",
         "WDI year 2023 for Egypt. Current US dollars beside current local currency. The local side is labeled EGP so the linter can see that it is not USD. No exchange rate is applied.",
         item(egypt, USD, population=population, lcu_currency="EGP"),
         item(egypt, LCU, population=population, lcu_currency="EGP")),
        ("Rate and proportion", "An exact change of scale leaves the basis and value unchanged.",
         item(germany, URB, population="Germany", lcu_currency="EUR"),
         item(germany, URB, population="Germany", lcu_currency="EUR", reexpress=True)),
        ("Same GDP, different currencies",
         "The two WDI observations report Germany’s GDP in current USD and EUR. NumberLine does not convert currencies.",
         item(germany, USD, population="Germany", lcu_currency="EUR"),
         item(germany, LCU, population="Germany", lcu_currency="EUR")),
        ("Different reporting periods", "Same series and currency, but the reviewer must account for the time difference.",
         item(germany, USD, "2022", population="Germany", lcu_currency="EUR"),
         item(germany, USD, population="Germany", lcu_currency="EUR")),
        ("Percentages with different denominators",
         "Each percentage describes a different event and population denominator.",
         item(germany, URB, population="Germany", lcu_currency="EUR"),
         item(germany, UEM, population="Germany", lcu_currency="EUR")),
        ("Population and GDP", "Headcount and money do not share a numeric dimension.",
         item(germany, POP, population="Germany", lcu_currency="EUR"),
         item(germany, USD, population="Germany", lcu_currency="EUR")),
        ("Denominator omitted from annotation",
         "The source has a denominator, but the reviewer intentionally left the right-hand annotation blank. The observations are unchanged.",
         item(germany, URB, population="Germany", lcu_currency="EUR"),
         item(germany, URB, population="Germany", lcu_currency="EUR", omit="denominator")),
    ]
    document = bytearray(
        ("# Annotated World Development Indicators comparisons\n\n"
         "Egypt and Germany. The World Bank: World Development Indicators (WDI); CC BY 4.0.\n\n").encode())
    comparisons, labels = [], {}
    for i, (name, description, left, right) in enumerate(pairs, start=1):
        id_ = f"WDI-{i:02d}"
        labels[id_] = {"title": name, "description": description}
        document.extend(f"## {name}\n\n".encode())
        comparison = {"id": id_, "operation": "compare"}
        for side, (title, excerpt, annotation, url) in zip(("left", "right"), (left, right)):
            start = len(document)
            document.extend(excerpt.encode())
            comparison[side] = dict(annotation, sourceId=f"{id_}-{side}",
                                    span={"start": start, "end": len(document)})
            document.extend(b"\n\n")
            labels[id_][side] = {"title": title, "source": url}
        comparisons.append(comparison)
    target.mkdir(parents=True, exist_ok=True)
    (target / "passage.md").write_bytes(document)
    record = finding_record(egypt)
    files = {
        "claims.json": {"schemaVersion": "1",
                        "document": {"id": "wdi-reviewed",
                                     "sha256": hashlib.sha256(document).hexdigest(),
                                     "encoding": "UTF-8"},
                        "comparisons": comparisons},
        "examples.json": labels,
        "sources.json": germany,
        "egypt.json": egypt,
        "finding.json": record,
    }
    for name, value in files.items():
        (target / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    page = target / "index.html"
    if not page.exists():
        raise SystemExit("copy demo/index.html into the site before prepare_demo.py")
    text = page.read_text(encoding="utf-8")
    marker = "<!--FINDING-->"
    if marker not in text:
        raise SystemExit("index.html is missing <!--FINDING-->")
    page.write_text(text.replace(marker, finding_html(egypt, record), 1), encoding="utf-8")


def stamp(target):
    report = json.loads((target / "report.json").read_text(encoding="utf-8"))
    comparison = next(item for item in report["comparisons"] if item["id"] == FINDING_ID)
    finding = next(item for item in comparison["findings"] if item["ruleId"] == "NL-CURRENCY")
    verdict = f"{comparison['verdict']} · {finding['ruleId']}. {finding['message']}"
    page = target / "index.html"
    text = page.read_text(encoding="utf-8")
    marker = "<!--VERDICT-->"
    if marker not in text:
        raise SystemExit("index.html is missing <!--VERDICT-->")
    page.write_text(text.replace(marker, html.escape(verdict), 1), encoding="utf-8")


def main():
    args = sys.argv[1:]
    stamp_only = False
    if "--stamp" in args:
        stamp_only = True
        args.remove("--stamp")
    target = Path(args[0] if args else ROOT / "target" / "site")
    if stamp_only:
        stamp(target)
        return
    write_site(target, load("snapshot.json"), load("egypt.json"))


if __name__ == "__main__":
    main()
