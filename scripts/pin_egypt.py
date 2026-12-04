#!/usr/bin/env python3
"""Pin Egypt WDI cells used by the first-screen finding.

Reads World Bank bulk CSV archives (downloaded or passed with --archives) and
writes examples/wdi/egypt.json. Does not modify the Germany snapshot.
"""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CODES = ("NY.GDP.MKTP.CD", "NY.GDP.MKTP.CN", "PA.NUS.FCRF")
URL = "https://api.worldbank.org/v2/en/indicator/{code}?downloadformat=csv"
YEARS = [str(year) for year in range(2016, 2024)]
ECONOMY = "EGY"


def archive_bytes(code, archives):
    if archives:
        return (archives / f"{code}.zip").read_bytes()
    with urllib.request.urlopen(URL.format(code=code), timeout=120) as response:
        return response.read()


def parse(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        data_name = next(name for name in archive.namelist() if name.startswith("API_"))
        indicator_name = next(name for name in archive.namelist() if name.startswith("Metadata_Indicator"))
        country_name = next(name for name in archive.namelist() if name.startswith("Metadata_Country"))
        text = archive.read(data_name).decode("utf-8-sig")
        indicator = next(csv.DictReader(io.StringIO(archive.read(indicator_name).decode("utf-8-sig"))))
        countries = list(csv.DictReader(io.StringIO(archive.read(country_name).decode("utf-8-sig"))))
    updated = ""
    header = ""
    body = []
    started = False
    for line in text.splitlines(keepends=True):
        if line.startswith('"Last Updated Date"'):
            updated = next(csv.reader([line]))[1]
        if line.startswith('"Country Name"'):
            header = line
            started = True
            continue
        if started:
            body.append(line)
    rows = list(csv.DictReader([header, *body]))
    return updated, rows, indicator, countries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, help="Directory of {indicator}.zip files")
    parser.add_argument("--out", type=Path, default=ROOT / "examples/wdi/egypt.json")
    parser.add_argument("--accessed", default="2026-12-04")
    args = parser.parse_args()
    series = {}
    country_note = ""
    economy_name = ""
    for code in CODES:
        raw = archive_bytes(code, args.archives)
        updated, rows, indicator, countries = parse(raw)
        if any(row["Indicator Code"] != code for row in rows):
            raise SystemExit(f"unexpected indicator rows in {code}")
        economy = next(row for row in rows if row["Country Code"] == ECONOMY)
        country = next(row for row in countries if row["Country Code"] == ECONOMY)
        economy_name = economy["Country Name"]
        if code == "NY.GDP.MKTP.CN":
            country_note = country["SpecialNotes"]
        nonempty = sum(bool(row.get(str(year))) for row in rows for year in range(1960, 2026))
        series[code] = {
            "name": economy["Indicator Name"],
            "sourceNote": indicator["SOURCE_NOTE"],
            "sourceOrganization": indicator["SOURCE_ORGANIZATION"],
            "url": f"https://data.worldbank.org/indicator/{code}",
            "download": URL.format(code=code),
            "archiveSha256": hashlib.sha256(raw).hexdigest(),
            "archiveBytes": len(raw),
            "providerUpdated": updated,
            "nonemptyCellsInSource": nonempty,
            "values": {year: economy[year] for year in YEARS},
        }
    result = {
        "schemaVersion": "1",
        "attribution": "The World Bank: World Development Indicators (WDI)",
        "license": "CC BY 4.0",
        "licenseUrl": "https://www.worldbank.org/ext/en/legal/terms-conditions/datasets",
        "accessed": args.accessed,
        "economyCode": ECONOMY,
        "economyName": economy_name,
        "selection": (
            "Egypt is one of 22 economies in a 2026-12-04 World Bank API scan where 2022 "
            "current-USD GDP exceeded 20 billion and the 2022-to-2023 percent changes in "
            "NY.GDP.MKTP.CD and NY.GDP.MKTP.CN had opposite signs. The cells in this file "
            "were then read from the bulk CSV archives, not from that API response."
        ),
        "countryNote": country_note,
        "yearLabel": (
            "Claim periods use the WDI year code as 1 January through 31 December of that "
            "code. The country note says Egypt's national accounts are fiscal-year based "
            "with year-end 30 June. This file does not remap the code onto a fiscal span."
        ),
        "localCurrency": {
            "code": "EGP",
            "name": "Egyptian pound",
            "basis": (
                "Reviewer-supplied ISO 4217 alphabetic code so the linter can tell this "
                "local-currency series from US dollars. The WDI CSV says local currency "
                "units and does not print EGP."
            ),
            "checkedAgainst": "https://github.com/datasets/currency-codes/blob/main/data/codes-all.csv",
            "checkedOn": args.accessed,
            "checkedRow": "EGYPT, Egyptian Pound, EGP",
        },
        "series": series,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
