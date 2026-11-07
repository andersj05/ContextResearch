# Frozen execution environment

Prepared before fresh native coding admission, November 6 local / November 7
UTC, 2026. See [runtime metadata](runtime.json), [client metadata](client.json),
[task contracts](CONTRACTS.md) and the [prospective protocol](../../decision_tools/FRESH_PROTOCOL.md).

Use the separately copied Python 3.12.4 runtime with its recorded package
versions. Added binary-wheel dependencies are MarkupSafe 3.0.2, Trio 0.27.0,
cloudpickle 3.1.1, Pympler 1.1 and simplejson 3.20.1. The runtime installation
record preserves resolved dependencies. No target project setup script runs.
Native source imports must resolve inside the current checkout; installed target
packages are denied. Fresh per-actor attrs dependency copies support other
projects after Windows native deny ACLs have been applied to the installed
attrs target package.

The guarded pytest wrapper sets the checkout root, source paths and deterministic
Hypothesis seed 2026110701. It preserves each pinned project's pytest settings:
Jinja's ordinary import mode, attrs' importlib mode, and Marshmallow's exclusion
of static typing example files. External plugin autoload is disabled; the pinned
Hypothesis plugin is explicitly enabled. Runtime tests are evaluated; separate
typechecker, benchmark, coverage and documentation builds are outside scope.

TOMLKit's complete public conformance corpus is populated from the gitlink pinned
by both selected bases: `08ed8697864548b3cdb4b8decbf496bef47e1c82`. Its public
archive and tree/contents provenance are retained. There is no conformance-suite
exclusion. Original project skips remain visible; Python 3.14-specific attrs
integration tests are skipped on Python 3.12, while the ForwardRef classifier
regression executes.

Only b6 additionally deselects
`tests/test_utils.py::test_from_timestamp_with_overflow_value`. Its unmodified
source and upstream repair both raise the required ValueError with a Windows
message outside the test's platform-specific regex. The failure is unrelated to
nested partial loading and is preserved in the initial qualification records.
This exact deselection applies identically in both actor arms and trusted grading.

Marshmallow has two invalid-datetime parameters derived from the wall clock.
Their test definitions and exact strftime formats are checked unchanged before
normalizing those two case labels for coverage/replay comparisons. Raw names and
pass/fail outcomes remain intact. This does not freeze time or change test inputs.

All eight local native preflights pass exact-workspace Git inspection, source
import checks, actual guarded spawned-worker tests, a relevant public test file,
workspace writes and denials of evaluator material and existing other workspaces.
Git trust uses a forward-slash exact-directory command/environment value, with
no global setting. The native client may append its own entries; the observed
preflight records bound the claim.

Each coding identity gets a fresh ephemeral native session with network, web,
apps, plugins, memories and delegation disabled, and inherited project guidance
suppressed. Research/evaluator files, prior study actor folders, other current
workspaces and saved session paths are denied. Tested denials are not proof of
universal OS isolation. Within-episode provider state and declared helper-range
state remain available. Server revision, provider sampling seed and subscription
debit are not exposed. Reported tokens and elapsed time are not dollar charges.

The [local correction record](intake/QUALIFICATION_CORRECTIONS.md) preserves the
initial pytest-configuration errors, branch-tip/merge-base correction, platform
failure and dynamic-label accounting. These precede all fresh model admissions.
