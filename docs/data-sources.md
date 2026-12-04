# Demo data and provenance

**Attribution: The World Bank: World Development Indicators (WDI).** Individual
series name their contributing institutions in the pinned extracts. The World
Bank [dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets)
label this redistribution [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Inclusion does not imply endorsement. Raw archives are not committed.

Accessed 2026-12-04. Provider “Last Updated Date” on every archive below is
2026-11-11.

## What the demo pins

| Extract | Cells | What it is |
|---|---:|---|
| [examples/wdi/snapshot.json](../examples/wdi/snapshot.json) | 40 | Germany, five series, years 2016–2023 |
| [examples/wdi/egypt.json](../examples/wdi/egypt.json) | 24 | Egypt, three series, years 2016–2023 |
| **Pinned cells used by the demo** | **64** | No other numeric inputs are shown as data |

Nonempty country/economy-year cells in the source archives, counted for years
1960–2025. The current-USD archive is shared. The local-currency archive was
re-downloaded for Egypt and has a new digest; Germany’s eight values in that
newer file match the committed snapshot, so the nonempty count is not added
twice.

| Archive | SHA-256 | Nonempty cells | Used for |
|---|---|---:|---|
| [NY.GDP.MKTP.CD](https://api.worldbank.org/v2/en/indicator/NY.GDP.MKTP.CD?downloadformat=csv) | `b59613307aabc7ae8132ad79d002f9c5d86e3656542fb9bf6cdde48cfa1f6bda` | 14,811 | Germany and Egypt, current US$ |
| [NY.GDP.MKTP.CN](https://api.worldbank.org/v2/en/indicator/NY.GDP.MKTP.CN?downloadformat=csv) (Germany snapshot) | `8bc4e0f963553f65e274ce8c829754bea4aa6efb16860b90ab1734cb7b912113` | 11,866 | Germany, current local currency |
| [NY.GDP.MKTP.CN](https://api.worldbank.org/v2/en/indicator/NY.GDP.MKTP.CN?downloadformat=csv) (Egypt extract, 2026-12-04) | `9fa9b21cf3fdf8073a97efc01468bb2a04256049fced3883e038e9132c9710f3` | 11,866 | Egypt, current local currency |
| [SL.UEM.TOTL.ZS](https://api.worldbank.org/v2/en/indicator/SL.UEM.TOTL.ZS?downloadformat=csv) | `385dfa67f3b4a92695dde26277d58184cc54a86cd62298d1e433e3f60117f895` | 8,211 | Germany unemployment |
| [SP.POP.TOTL](https://api.worldbank.org/v2/en/indicator/SP.POP.TOTL?downloadformat=csv) | `3a11f7a63f61937ea2488dfe08f163bb597fb63b71bb1156a3bccb4b11dbb9d3` | 17,460 | Germany population |
| [SP.URB.TOTL.IN.ZS](https://api.worldbank.org/v2/en/indicator/SP.URB.TOTL.IN.ZS?downloadformat=csv) | `2e38bb999cb0daddef56d3e33e3f8b54a88ee31eac7e356bc07b26814ba42614` | 17,490 | Germany urban share |
| [PA.NUS.FCRF](https://api.worldbank.org/v2/en/indicator/PA.NUS.FCRF?downloadformat=csv) | `e02ef1f67a3947dd31d6bf18a7002872f828b42e68de09253a1cf0a2bba0170b` | 12,640 | Egypt official exchange rate |

Distinct nonempty cells across the Germany snapshot archives plus the exchange-rate
archive: 14,811 + 11,866 + 8,211 + 17,460 + 17,490 + 12,640 = **82,478**. The
newer local-currency file has the same nonempty count as the Germany snapshot’s
file and is not added again.

## First-screen finding

Egypt, WDI year codes 2022 and 2023, from `examples/wdi/egypt.json`:

| Series | 2022 | 2023 | Change, half-up to 2 decimals |
|---|---|---|---|
| NY.GDP.MKTP.CD, current US$ | 476747720364.742 | 395926071447.591 | −16.95% |
| NY.GDP.MKTP.CN, current local currency | 7842500000000 | 10155400000000 | +29.49% |
| PA.NUS.FCRF, official LCU per US$ | 19.1604397412204 | 30.626413698031 | +59.84% |

The two GDP changes are **46.44 percentage points** apart and have opposite
signs. NumberLine classifies the 2023 GDP levels as `incompatible_currency`
and does not apply PA.NUS.FCRF.

Egypt was chosen, not sampled at random. On 2026-12-04 an API scan of
NY.GDP.MKTP.CD and NY.GDP.MKTP.CN found 22 economies whose 2022 current-USD GDP
exceeded 20 billion and whose 2022-to-2023 percent changes had opposite signs.
The cells above were then read from the bulk CSV archives. The API response is
not the pin.

## Labels that are reviewer-supplied

- Germany’s local-currency GDP is annotated `EUR`. The WDI country note for
  Germany describes the euro conversion of EMU national currencies. The series
  itself says “local currency units”.
- Egypt’s local-currency GDP is annotated `EGP` (Egyptian pound), the ISO 4217
  alphabetic code. Checked 2026-12-04 against the row `EGYPT, Egyptian Pound, EGP`
  in [datasets/currency-codes](https://github.com/datasets/currency-codes/blob/main/data/codes-all.csv).
  The WDI CSV does not print `EGP`. The code exists so the linter can see that
  the series is not US dollars. No rate is attached to it.
- Claim periods use each WDI year code as 1 January–31 December of that code.
  Egypt’s country note says national accounts are fiscal-year based with
  year-end 30 June from 1980 onward. The extract does not remap those codes
  onto a fiscal span, because the bulk file does not state the calendar dates
  the year code covers.
- The same country note says Egypt’s national accounts were updated to local
  constant prices with reference year 2022. The GDP cells in the finding are
  still NY.GDP.MKTP.CD and NY.GDP.MKTP.CN. Their indicator notes say current
  prices.
- The country note limits the alternative conversion factor (PA.NUS.ATLS) for
  Egypt to 1965–2021. The finding uses 2022 and 2023, and it shows PA.NUS.FCRF
  (official exchange rate) rather than the Atlas factor. That rate’s source
  organization is the IMF International Financial Statistics database, as
  republished in this WDI archive.

## Other demo comparisons

The desk also classifies Germany observations from the 40-cell snapshot:
a rate rewritten as a proportion, USD GDP beside EUR GDP, two years of USD GDP,
urban share beside unemployment, population beside GDP, and one urban
observation whose denominator annotation is intentionally blank. Those
annotations do not change the source values. `scripts/prepare_demo.py` builds
the passage, the claims, and `finding.json`.

Regenerate the Germany snapshot with `python3 scripts/fetch_data.py` (or
`--archives` for saved zips). Regenerate the Egypt extract with
`python3 scripts/pin_egypt.py`. A later provider revision can change values and
digests; the committed files are the ones the tests check.

## What is not open data

`fixtures/research-report.md` and `fixtures/claims.json` are an authored
behavioral oracle for the rule engine (mass conversion, malformed input, and
the 24 frozen cases). They are covered by the repository MIT license. They are
not a measurement of any economy, and the demo does not display them.
