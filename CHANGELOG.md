# Changelog

## Unreleased

- First screen shows Egypt’s 2022–2023 WDI GDP moving −16.95% in current US dollars and +29.49% in current local currency. The Java linter marks the 2023 levels incompatible (`NL-CURRENCY`) and does not apply the official exchange rate.
- Currency allowlist adds `EGP` as an identity code, with no exchange rate. `GBP` and other codes stay invalid.
- GitHub Pages workflow builds the static demo for `/numberline/` and deploys when Pages is enabled.

## 0.1.0

First working release.

- Local lint of a Markdown passage plus a structured claim file.
- Classifications: `compatible`, `incompatible`, and `unknown`, reported by issue class.
- Allowlisted mass and rate conversions, same-currency amounts, and exact reporting periods.
- Text and JSON reports with rule ids, basis differences, normalized values, and UTF-8 byte spans.
- Frozen 24-case fixture and hand oracle.
