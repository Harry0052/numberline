#!/usr/bin/env python3
"""Create a deterministic, small review snapshot from WDI bulk CSV archives."""

import argparse
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

CODES = ("NY.GDP.MKTP.CD", "NY.GDP.MKTP.CN", "SL.UEM.TOTL.ZS", "SP.POP.TOTL", "SP.URB.TOTL.IN.ZS")
URL = "https://api.worldbank.org/v2/en/indicator/{code}?downloadformat=csv"
YEARS = range(2016, 2024)
ECONOMY = "DEU"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, help="Read saved zip files; avoid network")
    parser.add_argument("--out", type=Path, default=Path("examples/wdi/snapshot.json"))
    args = parser.parse_args()
    result = {"schemaVersion": "1", "attribution": "The World Bank: World Development Indicators (WDI)",
              "license": "CC BY 4.0", "economyCode": ECONOMY, "economyName": "Germany",
              "series": {}}
    for code in CODES:
        url = URL.format(code=code)
        if args.archives:
            raw = (args.archives / f"{code}.zip").read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=60) as response:
                raw = response.read(3_000_001)
            if len(raw) > 3_000_000:
                raise ValueError("unexpected archive size")
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = [item for item in archive.infolist() if item.filename.startswith("API_")]
            if len(names) != 1 or names[0].file_size > 4_000_000:
                raise ValueError(f"unexpected CSV payload for {code}")
            stream = io.StringIO(archive.read(names[0]).decode("utf-8-sig"))
        date, header = "", ""
        for line in stream:
            if line.startswith('"Last Updated Date"'):
                date = next(csv.reader([line]))[1]
            if line.startswith('"Country Name"'):
                header = line
                break
        rows = list(csv.DictReader([header, *stream]))
        if not rows or any(row["Indicator Code"] != code for row in rows):
            raise ValueError(f"unexpected data shape for {code}")
        germany = next(row for row in rows if row["Country Code"] == ECONOMY)
        values = {str(year): format(Decimal(germany[str(year)]), "f") for year in YEARS}
        result["series"][code] = {
            "name": germany["Indicator Name"], "url": f"https://data.worldbank.org/indicator/{code}",
            "download": url, "archiveSha256": hashlib.sha256(raw).hexdigest(),
            "providerUpdated": date,
            "nonemptyCellsInSource": sum(bool(row.get(str(year))) for row in rows for year in range(1960, 2026)),
            "values": values,
        }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
