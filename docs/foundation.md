# Foundation selection

NumberLine retains the Java 21 implementation, [Maven wrapper](https://maven.apache.org/wrapper/),
and strict [Jackson](https://github.com/FasterXML/jackson-databind) JSON binding.
Jackson is actively maintained on the 2.x line and already implements streaming
constraints and explicit record binding; replacing it with manual parsing would
remove tested validation. [JUnit Jupiter](https://github.com/junit-team/junit-framework)
is maintained and already supplies parameterized tests; the project uses version 6
on Java 21 rather than introducing a second test runner. Maven Central and the
upstream release repositories were checked during this refresh. Version and
license information is in the POM and notices.

- [Indriya](https://github.com/unitsofmeasurement/indriya) handles broader physical
  units but cannot model denominator population, time window, or currency identity.
  The tested allowlist has three mass units and limited rate scales, so retaining
  exact BigDecimal factors avoids broadening scope; see the existing [probe](overlap.md).
- [picocli](https://github.com/remkop/picocli) would add rich argument parsing, but
  the existing small closed CLI already rejects malformed inputs and has CLI tests.
- [Spotless](https://github.com/diffplug/spotless) and [Checkstyle](https://github.com/checkstyle/checkstyle)
  are reasonable at larger scale; this change keeps compiler lint, a whitespace
  gate, and Node parse checks without imposing a sweeping source reformat.
- Browser dependencies: none. Native HTML controls plus ES modules preserve
  keyboard behavior and show Java's report without a second rule implementation.
- [JaCoCo](https://www.jacoco.org/jacoco/trunk/index.html) generates reports from
  the Maven test execution, without a third-party coverage upload.
