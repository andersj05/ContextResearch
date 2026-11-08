# Frozen task and regression contracts

Prepared before any coding admission on November 8, 2026. The eight tasks come
from five repositories; cattrs, Typeguard and JSON Schema are new to this
project's native studies. Freshness means unused tasks, not absence from model
training. Exact prompts, base/head commits and source paths are in
[tasks.json](tasks.json). Public source downloads and GitHub comparisons are
retained in [intake](intake/decisions.json); every downloaded asset matches its
original provenance hash. No source-policy outputs or coding outcomes were
used to choose this cohort.

| Task | Repair contract and observed regression coverage | Public passes | Base failures | Reference passes | Skips |
|---|---|---:|---:|---:|---:|
| c1, cattrs #819 | Bare/typed and empty/nonempty deques; attrs/dataclass fields; custom element hooks; existing msgspec conversion behavior | 1060 | 6 | 1071 | 37 |
| c2, cattrs #788 | Converter default inheritance in both dict-hook entry points, explicit/field override precedence, attrs/dataclasses, renamed fields, subclass/discriminator round trips | 1003 | 8 | 1057 | 17 |
| c3, Typeguard #565 | Empty-tuple annotations through direct checks, decorators and import hooks; nonempty rejection; existing tuple/Any behavior | 522 | 2 | 526 | 16 |
| c4, Typeguard #562 | Class-object Protocol checks ignore instance-only fields; retain ClassVar, actual-instance and method obligations | 518 | 1 | 520 | 16 |
| c5, JSON Schema #1351 | Schema-valued additional/unevaluated properties, successful and failed values, references/composition, named/pattern properties and non-object/boolean behavior | 7729 | 6 | 7746 | 71 |
| c6, TOMLKit #631 | AoT integer/slice replacement, insertion/deletion, negative/extended slices, atomic length rejection, list/JSON/TOML consistency | 1068 | 10 | 1080 | 0 |
| c7, TOMLKit #705 | Three comment APIs reject control characters without mutation; bare CR rejection; valid Unicode/tabs and LF/CRLF | 1325 | 93 | 1421 | 0 |
| c9, attrs #1428 | Actual pre-init values for required/default/factory and keyword-only fields, with existing initialization/validation behavior | 1340 | 2 | 1342 | 8 |

Counts are saved qualification observations, not agent results. Skips are
upstream environment/version skips and remain visible in every case list.
Qualification verifies that the full public case identities are retained by the
augmented reference suite. All selected base failures are test failures, with
zero collection/setup errors. The exact selected records and failing case IDs
are bound in [accepted.json](qualification/accepted.json).

Each task uses the complete feasible project test root: `tests`, or
`jsonschema/tests` for c5. Upstream reference test files are copied byte for
byte and are not edited. c5 preserves all public tests and adds the separate
[17-case schema regression file](supplemental_tests/c5/jsonschema/tests/test_transfer_evaluated_properties.py).
The c5 upstream JSON fixture change is retained as provenance, not substituted
for the public suite. TOMLKit's pinned public TOML conformance fixture is present
in both actor and evaluator environments.

The c7 upstream tests assert the `Comment cannot contain` diagnostic prefix;
the final prompt explicitly states it. This was reconciled before admission.
The contracts describe observable behavior, not a required patch location.
Passing tests does not prove complete correctness beyond the stated suite.

Actors see the base source and public tests. They do not see these contracts,
reference code, augmented tests, other actors or saved research results.
Only changes under the declared production roots are replayed into a pristine
trusted checkout. Actor edits to tests, pytest settings or helper files cannot
weaken the trusted tests; helper changes invalidate the run's integrity.

