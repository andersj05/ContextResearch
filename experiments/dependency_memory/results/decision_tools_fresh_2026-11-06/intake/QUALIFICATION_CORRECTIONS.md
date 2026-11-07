# Local qualification corrections before allocation

No fresh native coding identity has been admitted. Keep all initial local
qualification records, including their errors.

The first runner forced importlib mode and used its hidden configuration
directory as pytest's implicit root. Jinja's public tests rely on normal
prepend imports and resource modules; this caused three setup errors and four
unrelated failures. Marshmallow's project configuration excludes static typing
examples, which the initial generic configuration incorrectly collected as
runtime tests. Preserve each pinned project's pytest settings and set the
checkout root explicitly. This corrects the execution environment without
changing project source or excluding additional runtime tests.

The initial TOMLKit b7 public-case comparison also detects that replacing a test
file from the PR head would drop tests from the reported base branch tip.
Authoritative pinned commit comparisons show that b1 and b7 have diverged from
those tips. Use the actual merge-base commits for these two candidates and keep
the original archives, provenance, metadata and grades. Both reference patches
then describe the intended change against their own pre-fix source rather than
reverting unrelated intervening work. All eight compare responses are retained;
the other six bases already equal their merge bases.

These are intake and local-runner corrections, not model-based task selection
or replacements of failed coding episodes. Controller code and the prospective
protocol remain frozen. The final task allocation and runtime contract are still
pending. Every subsequent qualification receives a separate revision label.

The b6 public suite has one unrelated Windows datetime overflow-message mismatch
on both original and reference source. Its single exact node is deselected in
the declared task configuration before allocation; all other runtime tests stay
enabled. Its full failing results remain preserved.

Both Marshmallow snapshots parameterize two invalid-datetime examples with the
current wall clock. Their raw pytest IDs differ across executions even though
the complete decorated test definitions are unchanged. Verify those ASTs and
the two exact datetime.now().strftime formats, then normalize only these two
case-label shapes when comparing coverage. Preserve every original label and
outcome, record the aliases, and do not change test execution or pass/fail status.
The accepted qualification ledger re-assesses saved records with this explicit
identity rule; it does not rerun or replace the successful checks.
