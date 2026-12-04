# Validation

Checked 2026-12-04 on this tree. The public demo uses pinned World Bank
cells. The 24-case file under `fixtures/` is an authored rule oracle, not a
dataset and not what the demo shows.

## First-screen finding

Egypt, Arab Rep. World Bank WDI year codes 2022 and 2023. Cells are the
strings in `examples/wdi/egypt.json`, read from the bulk CSV archives named in
[data sources](data-sources.md). Provider update on those archives: 2026-11-11.
Accessed 2026-12-04.

| Series | 2022 | 2023 | Change |
|---|---|---|---|
| NY.GDP.MKTP.CD, current US$ | 476747720364.742 | 395926071447.591 | −16.95% |
| NY.GDP.MKTP.CN, current local currency | 7842500000000 | 10155400000000 | +29.49% |
| PA.NUS.FCRF, official LCU per US$ | 19.1604397412204 | 30.626413698031 | +59.84% |

Change is `(end − start) / start × 100`, half-up to two decimal places.
Source levels are not rounded. The GDP changes are 46.44 percentage points
apart and have opposite signs.

Exact unrounded percents, from the same formula at 60 digits of working
precision, as stored in the generated `finding.json`:

- US dollars: -16.9527079972857245749471234955977058096233823364406405128523
- Local currency: 29.4918712145361810647115078100095632770162575709276378705770
- Exchange rate: 59.8419144428273402254375146187994564867547838076687305633373

`web-tests/report.test.mjs` recomputes the shown percents from the Egypt file
with Python `decimal` and checks `finding.json`, the built HTML, and these
three rounded values.

## What the Java linter did with that pair

`WDI-01` compares the 2023 current-US$ level with the 2023 current-local-currency
level. Observed text report:

```text
summary: total=7 compatible=1 incompatible=5 unknown=1
WDI-01 verdict=incompatible
rules: NL-CURRENCY NL-CONVERSION-NOT-ATTEMPTED NL-ARITHMETIC-SKIPPED
issues: incompatible_currency
basis currency rule=NL-CURRENCY left="USD" right="EGP"
arithmetic: not_evaluated reason=basis_incompatible
```

Issue-class counts on the seven-comparison demo: incompatible_unit 1,
incompatible_currency 2, incompatible_period 2, incompatible_numerator 1,
incompatible_denominator 1, unknown_missing_denominator 1.

The linter did not apply PA.NUS.FCRF. It did not compute the percent changes.
Those percents are a presentation of the pinned cells. The verdict is only
that the declared currencies differ. `EGP` is a reviewer-supplied ISO 4217
label; the CSV says “local currency units” and does not print the code.
`scripts/demo.sh` fails if the summary or the USD/EGP basis line is absent.

Egypt’s country note says national accounts are fiscal-year based with
year-end 30 June, and that an alternative conversion factor applied for
1965–2021. The finding years are 2022 and 2023. Claim periods are the WDI
year code written as 1 January–31 December. They are not a fiscal remap.
The same note mentions a constant-price reference year of 2022. The two GDP
series used here are the current-price indicators, whose own notes say
current prices.

## Demo inputs

- 24 Egypt cells (three series, 2016–2023) and 40 Germany cells (five series,
  2016–2023). 64 pinned values.
- Source archives hold 82,478 nonempty cells for 1960–2025 across the six
  distinct files counted in [data sources](data-sources.md). The newer
  local-currency digest is not added a second time.
- No simulated economy. No exchange-rate model. The authored 24-case fixture
  is not part of this count.

## Engine checks on this machine

Host: Linux. Java: OpenJDK 21.0.13.0.3 (2026-10-24). Maven Wrapper 3.9.16.

`./mvnw -B -ntp verify` on 2026-12-04:

```text
Tests run: 11, Failures: 0, Errors: 0, Skipped: 0
```

`node --test web-tests/*.test.mjs` after `scripts/build_site.sh`:

```text
tests 5
pass 5
fail 0
```

`PerformanceTest` completed in 0.083 seconds in that same verify (one warmup
plus 50 lints of the authored fixture). The browser was then opened at
`http://127.0.0.1:8765/numberline/`, which is the Pages base path. The first
screen showed −16.95% and +29.49%, the desk loaded seven comparisons, and
changing the selector moved the badge from incompatible to compatible and
then to unknown.

`FixtureTest` still requires every row of `fixtures/oracle.json` to match the
engine on verdict, issue class, normalized magnitude, and arithmetic status.
That oracle is hand-written behavioral input: 10 compatible, 9 incompatible,
and 5 unknown on a 24-comparison passage. It is not a measure of WDI, and the
demo does not display it. Invalid inputs (`NaN`, an unknown unit, a bad hash,
a split code point, an unknown JSON property) still fail before a report is
written.

## What this does not validate

- That Egypt’s fiscal year code means 1 July through 30 June. The bulk file
  does not say which calendar dates the year code covers.
- That the official exchange rate explains the whole gap. The rate is shown
  beside the GDP series and is not applied.
- Free-text extraction. Reviewers write the spans.
- A fresh OSV query. Runtime jars are still Jackson 2.23.0 / 2.23, as shaded
  by this build. The 2026-11-23 OSV check in the previous note was not repeated.
