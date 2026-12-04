# NumberLine development guide

- Java 21; `./mvnw -B -ntp verify` compiles, lints the Java build, tests, and packages.
- `make verify` also builds the static demo and runs Node contract tests.
- `make demo` serves the data-backed reviewer at http://127.0.0.1:8000.
- Keep BigDecimal values exact. Separate compatibility, arithmetic, and source
  truth. Treat source excerpts as literal text. Do not check in private files.
- For dataset updates use `scripts/fetch_data.py` and review provenance and changes.
