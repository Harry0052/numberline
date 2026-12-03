#!/usr/bin/env python3
"""Create source-spanned claims from fixed, human-reviewed WDI pairings."""

from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TARGET = Path(sys.argv[1] if len(sys.argv) == 2 else ROOT / "target" / "site")
DATA = json.loads((ROOT / "examples/wdi/snapshot.json").read_text(encoding="utf-8"))
USD, EUR = "NY.GDP.MKTP.CD", "NY.GDP.MKTP.CN"
UEM, POP, URB = "SL.UEM.TOTL.ZS", "SP.POP.TOTL", "SP.URB.TOTL.IN.ZS"
DEFAULT_YEAR = "2023"


def item(code, year=DEFAULT_YEAR, *, reexpress=False, omit=None):
    value = DATA["series"][code]["values"][year]
    start, end = f"{year}-01-01", f"{year}-12-31"
    unit, currency, numerator, denominator = {
        USD: ("money", "USD", None, None), EUR: ("money", "EUR", None, None),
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
    annotation = dict(value=value, unit=unit, currency=currency, periodStart=start, periodEnd=end,
                      numerator=numerator, denominator=denominator, populationKey="Germany")
    if omit is not None:
        annotation[omit] = None
    title = f"{DATA['series'][code]['name']} · Germany · {year}"
    return title, f"{title}: {value} {label}", annotation, DATA["series"][code]["url"]


pairs = [
    ("Rate and proportion", "An exact change of scale leaves the basis and value unchanged.",
     item(URB), item(URB, reexpress=True)),
    ("Same GDP, different currencies", "The two WDI observations report GDP in current USD and EUR. NumberLine does not convert currencies.",
     item(USD), item(EUR)),
    ("Different reporting periods", "Same series and currency, but the reviewer must account for the time difference.",
     item(USD, "2022"), item(USD)),
    ("Percentages with different denominators", "Each percentage describes a different event and population denominator.",
     item(URB), item(UEM)),
    ("Population and GDP", "Headcount and money do not share a numeric dimension.",
     item(POP), item(USD)),
    ("Denominator omitted from annotation", "The source has a denominator, but the reviewer intentionally left the right-hand annotation blank. The observations are unchanged.",
     item(URB), item(URB, omit="denominator")),
]

document = bytearray(("# Annotated World Development Indicators comparisons\n\n"
                      "Germany. The World Bank: World Development Indicators (WDI); CC BY 4.0.\n\n").encode())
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
TARGET.mkdir(parents=True, exist_ok=True)
(TARGET / "passage.md").write_bytes(document)
for file, value in (
    ("claims.json", {"schemaVersion": "1",
                     "document": {"id": "wdi-germany",
                                  "sha256": hashlib.sha256(document).hexdigest(), "encoding": "UTF-8"},
                     "comparisons": comparisons}),
    ("examples.json", labels),
    ("sources.json", DATA),
):
    (TARGET / file).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
