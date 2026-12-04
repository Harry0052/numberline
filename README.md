# NumberLine

Language: **Java 21**.

[![Live demo](https://img.shields.io/badge/live-demo-146759)](https://harry0052.github.io/numberline/)
[![CI](https://github.com/Harry0052/numberline/actions/workflows/ci.yml/badge.svg)](https://github.com/Harry0052/numberline/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Java 21](https://img.shields.io/badge/language-Java%2021-b07219)](pom.xml)

**[Open the live demo](https://harry0052.github.io/numberline/).**
Mirror, if Pages is not up yet: [numberline-demo.harrymalhi.chatgpt.site](https://numberline-demo.harrymalhi.chatgpt.site/).

**Egypt, WDI years 2022–2023: GDP −16.95% in current US dollars and +29.49% in current local currency.**
The signs are opposite, 46.44 percentage points apart. NumberLine marks the 2023 levels incompatible (`NL-CURRENCY`) and does not apply the official exchange rate, which rose +59.84% in local currency units per US dollar.
Source: World Bank World Development Indicators, CC BY 4.0, provider update 2026-11-11. 64 pinned cells (40 Germany, 24 Egypt). Details in [data sources](docs/data-sources.md) and [validation](docs/validation.md).

![NumberLine first screen: Egypt GDP down 16.95% in US dollars and up 29.49% in local currency](docs/live-demo.png)

## Quickstart

With Java 21, Python 3, and Make:

```sh
make demo
```

Open <http://127.0.0.1:8000>. The first run of the Maven Wrapper fetches Maven and
build dependencies. After that, the demo reads the committed WDI extracts and
does not call an API. The browser does not need a model, API key, or account.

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
  windows, or determine source truth. Recognized currency codes are USD, EUR,
  and EGP, with no rate among them. Each input is bounded to 1 MiB and each
  report to 256 comparisons.

## Architecture

```mermaid
flowchart LR
    A[WDI bulk archives] --> B[Pinned Germany and Egypt cells]
    B --> C[Annotated Markdown and JSON claims]
    C --> D[Java validation and exact normalization]
    D --> E[Versioned linter report]
    E --> F[First-screen finding and comparison desk]
```

Java 21, Maven, Jackson, JUnit, and a dependency-free HTML/JS viewer.
The site uses relative links so GitHub Pages can serve it at `/numberline/`.
See [architecture](docs/ARCHITECTURE.md), [source data](docs/data-sources.md),
[tool choices](docs/foundation.md), and [threat model](docs/THREAT_MODEL.md).

## Verify and contribute

`make verify` runs JUnit, including the frozen 24-case behavioral oracle,
generates JaCoCo output locally, builds the demo, and checks the web view with
Node. The public demo uses the WDI extracts only. The 24-case file is an
authored rule fixture, not a published dataset.
See [validation](docs/validation.md), [contributing](CONTRIBUTING.md),
[conduct](CODE_OF_CONDUCT.md), and [security](SECURITY.md).

GitHub Pages publishes `target/site` when **Settings → Pages → Source** is
**GitHub Actions**. The workflow is [Publish NumberLine demo](.github/workflows/pages.yml).
Asset URLs are relative, which is what the project site at `/numberline/` needs.

## License

MIT. See [LICENSE](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).
World Bank and IMF attribution are in [data sources](docs/data-sources.md).
