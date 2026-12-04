# Architecture

```mermaid
flowchart LR
    WDI[WDI bulk data] --> S[Small checked-in snapshot]
    S --> C[Reviewed claims and passage]
    C --> V[Strict JSON and span validation]
    V --> J[BigDecimal normalization and basis rules]
    J --> R[Versioned JSON and text reports]
    R --> D[Read-only reviewer and static API]
```

The browser never classifies a comparison or accepts uploads. It displays the
version-1 report produced by the CLI, including source ranges and reasons. The
contract for the public read-only report endpoint is documented in
[OpenAPI](../demo/openapi.yaml). Classification, arithmetic and source accuracy
are separate concepts; the last is never evaluated.
