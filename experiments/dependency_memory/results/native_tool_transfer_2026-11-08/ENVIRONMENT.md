# Runtime qualification and pre-admission corrections

November 8, 2026. No coding identity was admitted while these issues were
resolved. The source selector, quality weight, interface and optional-use prompt
template remained bound by [controller_freeze.json](controller_freeze.json).
Runtime code and task descriptions are frozen separately at admission.

The dedicated interpreter is Python 3.12.4. Its launcher and all 61 installed
package versions are recorded in [runtime.json](runtime.json). The native client
and requested model catalog entry are in [client.json](client.json). The client
version is 0.167.0-alpha.3.2; its executable hash differs from the preceding
study and is pinned here. The requested model is gpt-5.6-luna at low effort.
Provider seed, server revision and subscription debit are unknown. No API key or
extra model is used.

The guarded test entry imports the target from the current source checkout,
preserves upstream pytest settings, uses a fixed Hypothesis seed and a private
temporary directory, and supports real Windows spawned workers. Arbitrary
pytest plugin autoload remains disabled. Required plugins are explicit.
cattrs enables its benchmark fixture with timing loops disabled; functional
cases still execute. Its complete property-based suite runs without a shortened
Hypothesis profile. Trusted grading has a 360-second allowance per task; native
coding retains its separate 600-second limit.

Source-only distribution metadata is constructed only where required:

- Typeguard declares its original pytest entry point. Its synthetic version
  is `0.0.0`, which gives a valid alphanumeric import-hook cache tag. This is
  metadata for the pinned source, not an installed Typeguard release. The
  explicit pytest plugin loads before source-origin verification at session
  start. The interpreter's Scripts directory and current source enter the mypy
  command/search path. Both upstream mypy tests and pytest-plugin tests pass.
- JSON Schema receives its source project name, synthetic snapshot version and
  original MIT license expression. The upstream CLI license test passes.
- No installed copy supplies a target implementation. Dependencies such as
  attrs are copied into the actor's declared dependency directory when needed,
  avoiding persistent deny ACLs from other actors. Target package origins and
  installed-target denials are probed in every actor.

The first extraction rejected JSON Schema's `json/tests/latest` symlink.
A declared internal-directory alias is now copied from its archived target;
unexpected or escaping links remain rejected before extraction. The original
partial attempt and raw archive are retained. TOMLKit's public fixture is the
pinned `toml-test` gitlink, with archive and source-tree provenance retained.

All earlier qualification records remain under [qualification](qualification/initial.json)
and [grading](grading/c1-initial-public.json). They are environment diagnostics,
not coding outcomes:

1. Initial cattrs reference grading exhausted the former 240-second allowance.
   The completed public/base runs remain valid; both reference suites pass with
   360-second headroom. The original grader source is retained.
2. The older attrs task needs repository-root conftest fixtures. Explicit
   `--confcutdir` restores them when the pytest config lives under `.context-tool`.
   Corrected public/base/reference checks retain the target's two failures and
   remove unrelated fixture errors.
3. Missing source metadata initially broke JSON Schema collection and
   Typeguard plugin discovery. Subsequent Typeguard revisions exposed an invalid
   synthetic cache tag and plugin reload/global-state interference. Explicit
   early plugin loading then exposed a strict assertion-rewrite warning because
   our wrapper had already imported Typeguard. Deferred import verification
   fixes startup ordering; all original tests remain enabled.
4. A `plugin-startup` attempt accidentally retained the earlier task flags after
   an exclusive-write guard rejected overwriting candidates. Its six startup
   failures remain recorded. The separate `plugin-deferred` records use the
   intended flag and pass qualification.
5. JSON Schema's first metadata revision omitted the license expression.
   The `configured-runtime` records include it and pass all public/reference
   cases, with six target failures on the unrepaired base.

[accepted.json](qualification/accepted.json) explicitly selects successful
qualification records rather than overwriting attempts. It reuses c1/c2
public/base and c6/c7 checks from the initial run: those checkouts have no root
conftest and require neither metadata nor deferred source imports. The timeout
increase does not change their completed executions. All eight tasks receive
fresh native and bundle preflights under the final wrapper, with record suffix
`final-runtime`; the earlier preflight generations remain separate.

All 16 final native/helper preflights pass concrete import, filesystem denial,
Git, write, representative public-test and spawned-worker checks. These are
tested boundaries, not a universal sandbox proof. Eighteen focused runner/audit
checks pass, including a real source-metadata plugin under strict warnings,
root fixtures, spawned pytest, raw CRLF/encoding fidelity, immutable replay,
balanced allocation and failure-loss arithmetic; see
[runner_checks.json](runner_checks.json). The earlier 18 interface/source-policy
checks are distinct. No coding smoke run was added.

