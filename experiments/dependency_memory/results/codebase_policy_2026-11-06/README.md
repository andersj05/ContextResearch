# Exact codebase policy results

Read the [findings](../../../../research/CODEBASE_POLICY_FINDINGS_2026-11-06.md)
for interpretation, the [protocol](../../codebase_policy/PROTOCOL.md) for the
frozen comparison, and the [model](../../codebase_policy/MODEL.md) for the exact
optimality scope.

The primary zero-error comparison uses the full query menu, uniform prior and
one synthetic unit per call plus one per 1,000 serialized response bytes.

| Family | Default reader cost | Exact optimum | Reduction | Repair success |
|---|---:|---:|---:|---|
| Routed configuration | 4.495 | 3.529 | 21.49% | Both 64/64 |
| Adapter parity | 2.769 | 2.225 | 19.65% | Both 4/4 |
| Local setting | 1.844 | 1.844 | 0% | Both 4/4 |

At this price the optimum is a single compact bundle. At zero per-call overhead,
the routed optimum instead makes two adaptive reads totaling 1,759 bytes. In the
atomic uniform parity case with overhead 1 and error penalty 16, optimal loss is
3.706 versus the one-step policy's 8 (50% repair error). Adding a bundle lets the
one-step policy match the full-menu optimum. All sensitivity outcomes remain in
the report, including ties and no-inspection choices under finite error costs.

## Evidence files

- [Design freeze](design_freeze.json): protocol and unchanged-reader hashes before comparison.
- [Population](population.json): all 72 versions, source hashes, allowed queries and packet links.
- [Executable grades](grades.json): initially failing function and both candidate repairs for every version.
- [Complete report](report.json): exact fractions for 144 configurations and 684 policy comparisons; independent Bellman checks and information diagnostics.
- [Primary transcripts](primary_traces.json): per-version queries, response IDs, bytes, costs, terminal repair and execution grade, plus the parity atomic diagnostic.
- [Primary trees](primary_trees.json): executable-policy decisions indexed by observations, with terminal patches.
- [CLI checks](cli_checks.json): standalone default requests agree with library observations for all three families.
- [Manifest](manifest.json): implementation and original evidence bindings.
- [Preparation timing](preparation_timing.json): one local preparation observation, separate from the synthetic actor objective.
- [Focused checks](focused_tests.txt): 16 passing invariant and reader-integration tests.
- [Fresh adaptive demo](demo_route_adaptive.json), [fresh bundle demo](demo_route_bundle.json) and [fresh default-reader demo](demo_route_default.json): actual reader calls and terminal patch execution.
- [Fresh parity optimum](demo_parity_atomic.json) and [retained one-step failure](demo_parity_myopic_failure.json): the combined-evidence diagnostic on actual source.
- [Independent full replay](experiment_replay.txt): regenerated source packets, executed candidate repairs, re-solved policies and compared every frozen result.
- [Artifact verification](artifact_verification.json): fresh demos, out-of-population rejection, PDF/source hashes and visual inspection of all four report pages.
- [Repository tests](offline_test_verification.json): all 1,210 discovered IDs accounted for, with 1,196 passes and 14 skips after an environment recheck.
- [Full repository validation](repository_validation.json): all 259 scientific check categories pass. The [final navigation check](navigation_validation.json) also covers the updated claim register and documentation.
- [Runtime and primary outcome audit](completion_audit_runtime.json): interpreter/platform details and complete primary-trace coverage.

`codebases/` contains the actual authored source, `packets/` the 620 canonical
reader responses, and `observations/` the shared adapted packets supplied to
policies. Source hashes remain in audit packets but cannot identify the hidden
version for the policy. All source, query and solver behavior is deterministic;
index timing is normalized only in the canonical audit packet.

These are constructed finite calculations with known priors and two public
candidate repairs, not independent LLM trials. There are zero new model calls.
The current reader is unchanged. Its default-first baseline receives optimal
continuation, and all policies use the same observation adapter. No natural-task,
token, dollar, latency, novelty or unrestricted-optimality claim follows.

The focused suite passed on its first run. The full repository suite initially
had eight errors in an existing dashboard module: the sandbox blocked its HTTP
client from reaching localhost with WinError 10013. Those same eight tests pass
outside the sandbox. The initial suite summary, original errors and recheck log
are retained. No scientific outcome, fixture, query menu or price was changed
after observing the comparison.

The experiment index freshness check, 49-source paper build and whitespace check
also pass. The four-page PDF is generated from the saved numeric results with
`scripts/export_codebase_policy_report.py`; all four rendered pages were visually
checked. Claim C76 is confined to this finite known-model experiment.
