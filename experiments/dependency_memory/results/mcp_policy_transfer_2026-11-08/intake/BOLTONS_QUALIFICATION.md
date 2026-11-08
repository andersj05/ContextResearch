# Boltons qualification settings before execution

Run all tests and module doctests under the already inventoried Python 3.12.4
runtime/pytest 9.1.1. Preserve pyproject.toml's doctest flags and disable only
pytest's cache writer. No installation or setup hook is needed. The four pinned
source pairs contain ordinary files only.

The reviewed test_socketutils.py exercises socket pairs and servers bound to
127.0.0.1 with ephemeral ports; it does not require an external service. Because
the workspace sandbox blocks these local operations, perform these trusted local
controls outside that sandbox and label the environment in each receipt. This
is public test execution, independent of the denied native-model smoke. Full
agent-boundary compatibility remains a separate pre-admission requirement; these
unconfined controls do not establish that a future restricted actor can run them.

For #458, the upstream patch changes both OrderedMultiDict implementations but
its added test exercises only dictutils. Add eight declared cases covering both
implementations: a one-shot iterable appended to an existing key for three input
lengths, and an empty iterable for a missing key. Check agreement among length,
keys, latest value, value lists and ordered multi-item views. The supplements are
added only to augmented/reference controls, without replacing any upstream case.
No model or selector output was observed to construct these tests.

The earlier ordered exclusions are #610 (conflicting original rotation assertions
inside a mixed sweep), #609 (94 changes mixed with new APIs/semantic migrations,
without one isolated task behavior), #513 (already used in the prior inventory),
and #481 (sweep explicitly removes legacy test cases). The saved search response
contains those disclosures. Do not select an attractive sub-fix from those sweeps.
