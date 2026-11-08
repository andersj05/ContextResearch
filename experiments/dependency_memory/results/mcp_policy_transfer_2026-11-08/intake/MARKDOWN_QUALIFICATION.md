# Markdown qualification settings before execution

Use Python 3.12.4 from the saved C80 runtime read-only, with no installation.
Runtime origins and installed versions are captured separately. Full unittest
discovery matches upstream tox.ini and respects its load_tests hooks. Do not use
pytest collection as a replacement for these hooks. Keep every discovered case,
including original skips. Optional tidylib normalization and Pygments cases may
skip according to upstream's own availability/version checks; record every reason.
Coverage, docs builds, link checking, spelling and style are not repair tests.

Short extension names need distribution entry points. Generate those literal
entries from each pinned pyproject.toml into local .dist-info metadata; never
execute setup/build hooks or modify imports/production code. The local metadata
version 0.0 is a discovery placeholder, not the package's code version.

For each candidate run pristine production/public tests, base production with
the exact upstream test-file changes, and upstream production with those tests.
Compare all public case IDs and explicitly audit changes to existing assertions.
An upstream expected-output correction is not silently counted as preserving
the old assertion. For #1691 add a fourth reference-production/original-tests
control to expose the three changed expected renderings. If original assertions
conflict with the requested new behavior, record that mismatch before deciding
eligibility under the frozen preserve-public-cases requirement. Do not repair
the nested upstream tests, count them as executed, or invent test outcomes.
