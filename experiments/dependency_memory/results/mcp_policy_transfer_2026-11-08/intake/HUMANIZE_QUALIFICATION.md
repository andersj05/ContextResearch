# Humanize qualification settings before execution

Use the inventoried Python 3.12.4 runtime, pytest 9.1.1, freezegun 1.5.0 and
pytest-benchmark 5.1.0. Load only the explicit benchmark plugin and disable its
timing loop; every benchmark function still executes once. Preserve the original
project pytest settings. Run all tests and source-module doctests. Missing
gettext command-line tools may skip upstream's two catalog-update toolchain
tests; do not skip translation behavior tests. Capture every skip and all named
collection/setup/call/teardown outcomes plus native JUnit XML.

The reviewed polib 1.2.0 wheel is retained under runtime_assets (SHA256
1c77ee1b81feb31df9bca258cbc58db1bbb32d10214b173882452c73af06d62d).
It was downloaded with pip download --only-binary=:all: --no-deps; no installation
was performed. Its six members comprise polib.py and distribution metadata,
including the MIT license. Review found standard-library parsing/binary output
imports and no network/subprocess calls. Import the bound wheel directly to
compile every pinned .po into .mo for each control; retain input/output hashes.
Do not use compiled catalogs from another task or silently skip missing locales.
This compiler does not replace the unavailable GNU gettext update-tool checks.

The archive omits hatch-vcs's generated _version.py. Add only a declared
__version__ = "0+intake" metadata stub identically in every condition, without
executing a repository setup hook. There is no test of the release version in
the reviewed suite. No existing source function or test is rewritten.

The first four behavior candidates include two .po-only repairs (#471, #461),
one cross-module locale mapping repair (#465), and one integer overflow fix
(#392). Catalog-only edits are not excluded merely because Python source tools
may be less useful; ordinary source access remains available in every future
arm. Exact translated expectations come from the upstream tests; linguistic
correctness has not been independently adjudicated. No source selector or model
has been run to choose these tasks.
