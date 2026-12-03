# NumberLine

[![Live demo](https://img.shields.io/badge/live-demo-146759)](https://numberline-demo.harrymalhi.chatgpt.site/)
[![CI](https://github.com/Harry0052/numberline/actions/workflows/ci.yml/badge.svg)](https://github.com/Harry0052/numberline/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-blue.svg)](CHANGELOG.md)
[![Coverage report](https://img.shields.io/badge/coverage-CI%20artifact-595d70.svg)](https://github.com/Harry0052/numberline/actions/workflows/ci.yml)

Flag numerical comparisons that use incompatible units, denominators, currencies, or reporting periods.

**[Open the live demo](https://numberline-demo.harrymalhi.chatgpt.site/).** Review six
annotated comparisons drawn from the World Bank's World Development Indicators
for Germany. Try **Same GDP, different currencies** to see why the engine
declines arithmetic, or **Rate and proportion** to see exact normalization.

![The live NumberLine comparison reviewer, showing the data-backed comparison menu](docs/live-demo.jpg)

## Quickstart

With Java 21, Python 3, and Make:

```sh
make demo
```

Open <http://127.0.0.1:8000>. The first run of the Maven Wrapper fetches Maven and
build dependencies; the demo otherwise runs from the committed public data
snapshot without external API calls. The browser does not need a model, API key,
or account.

## CLI

Run the linter against the demo's generated source and annotations:

```sh
./scripts/build_site.sh
java -jar target/numberline-0.1.0.jar lint \
  --document target/site/passage.md \
  --claims target/site/claims.json \
  --format text \
  --output target/wdi-report.txt
```

The same [versioned report JSON](demo/openapi.yaml) feeds the browser. To lint
your own file, see the [annotation contract](docs/data-contract.md). Exit codes:
0 report written, 1 usage or missing file, 2 invalid input, 3 findings when
`--fail-on findings` is enabled. Reports are local unless you distribute them.

## What it checks

- Match explicitly declared bases and classify each comparison as compatible,
  incompatible, or unknown.
- Normalize supported physical units and rate scales using exact BigDecimal
  factors. Compare magnitudes only after bases match.
- Locate annotations by exact UTF-8 byte range and explain warnings with stable
  rule IDs. Distinguish malformed inputs from missing basis.
- Do not apply exchange rates, infer definitions from prose, prorate reporting
  windows, or determine source truth. The CLI allows only USD and EUR as currency
  identifiers and bounds each input to 1 MiB and each report to 256 comparisons.

## Architecture

```mermaid
flowchart LR
    A[WDI snapshots or reviewer files] --> B[Annotated Markdown and JSON claims]
    B --> C[Java validation and exact normalization]
    C --> D[Versioned linter report]
    D --> E[CLI output]
    D --> F[Read-only web reviewer]
```

Java 21, Maven, Jackson, JUnit, and a dependency-free HTML/JS viewer.
See [architecture](docs/ARCHITECTURE.md), [source data](docs/data-sources.md),
[tool choices](docs/foundation.md), and [threat model](docs/THREAT_MODEL.md).
Current scope is intentionally narrow; potential future work includes additional
supported units and clearer review of explicitly declared comparison purpose,
without conflating compatibility and source truth.

## Verify and contribute

`make verify` runs JUnit (including the frozen 24-case historical oracle),
generates JaCoCo output locally, builds the demo and exercises the web view model
with Node. The public demo and quickstart use real data only; historical tests
remain behavioral input-validation cases and are never published as demo data.
See [validation](docs/validation.md), [contributing](CONTRIBUTING.md),
[conduct](CODE_OF_CONDUCT.md), and [security](SECURITY.md).

To deploy from `main` on GitHub Pages, set **Settings → Pages → Source** to
**GitHub Actions** and run **Publish NumberLine demo**. The public demo linked
above runs on a separate free static host; no GitHub Pages setup is required to
try it.

## License

MIT. See [LICENSE](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).
World Bank data and upstream attribution are covered separately in
[data sources](docs/data-sources.md).
