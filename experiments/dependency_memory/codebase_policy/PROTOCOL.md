# Optimal inspection policies for small codebases

Frozen design dated November 6, 2026, before generating comparison results.
The user requests executable small codebases, an exact optimal policy, a
comparison with the existing context reader, and a report of the findings.
This is a constructed finite experiment, not a new model or native Codex run.

## Requirements and population

Use three authored Python families, enumerating every version without sampling:

1. **Routed configuration:** four possible routes and four binary configuration
   values, giving 64 versions. Implement a missing function that returns the
   selected route's value, 10 or 20. Inspection of an unselected value is optional.
2. **Adapter parity:** two binary endpoint polarities, giving four versions.
   Repair an encoder by choosing whether to invert its input. Both endpoint
   values jointly determine the repair; either alone leaves a uniform repair bit.
3. **Local setting:** one binary setting and one unrelated binary setting,
   giving four versions. The entry definition alone determines the repair.

Each version is a runnable repository with an initially incomplete solution.
Execute both allowed candidate patches in a fresh interpreter, against the
actual repository behavior on the entire declared input domain. Verify that the
unpatched solution fails and exactly one candidate succeeds. Candidates and
family semantics are public; this measures information acquisition for choosing
between repairs, not discovering arbitrary patches or understanding unseen code.

Use uniform priors and a separate skewed prior: binary values independently have
probability 1/8 of being one; routed configuration uses route probabilities
7/10, 1/10, 1/10, 1/10. These are declared distributions, not empirical estimates.
No seeds are needed because all versions are enumerated.

## Shared tools and information access

Keep the November 5 code_navigation/nav.py implementation unchanged and bind its
SHA-256. Generate source packets through its actual Index.context and bounded
functions, with the CLI's 12,000-byte cap and 12-item limit. Check representative
CLI calls independently. No truncation is expected; any truncated packet fails
the experiment's setup rather than silently granting missing information.

The **full menu** consists of the entry definition at depths 0, 1 and 2, each
relevant leaf definition at depth 0, and all relevant leaves in one depth-0
request. The **atomic menu** contains only the individual leaf requests. Keep
duplicate-information actions available: their different costs matter. The local
family's only relevant leaf is its entry. No hidden grader or test output is a
query; candidate repairs are terminal actions. The nuisance setting is accessible
in the repository but does not appear in this deliberately restricted menu.

Every policy receives the same family, task, candidate repairs, prior, allowed
actions, public observation likelihood table and costs. It knows the finite
generative model, but not the current version's identity. The exact policy is
Bayesian with known likelihoods, not a clairvoyant instance-specific oracle.
The actor's state contains only its previous observations and resulting posterior.
The environment chooses the instance; the policy cannot read files directly.
This is trusted-function separation, not OS isolation for an untrusted agent.

An explicit shared response adapter removes repository/file hashes, global index
statistics, index timing, and the old response byte count, then recomputes the
serialized response length. Source, line numbers, names, imports, warnings,
unresolved references, omissions and continuation fields are preserved. All
policies see these same adapted packets. A finite known-world table could decode
a whole repository from its hash; unredacted hash identification is audited as a
separate leakage diagnostic. It is not counted as successful navigation.
Canonical audit packets retain hashes but set index timing to zero for replay.

There is no memory limit or irreversible deletion. Already seen observations can
be retained without cost. Indexing reads the repository internally; that work is
not free in practice. The synthetic per-call overhead below represents a chosen
price, not a measured index-time or API-cost claim. Report actual indexing timing
separately as a single implementation observation.

## Objectives and comparisons

Charge each query **h + serialized adapted response bytes / 1000** synthetic
units, including JSON overhead. Set h to 0, 1 and 4. Bytes are not tokens or
dollars. Repeated or redundant reads would be charged. Stop and select a patch
when appropriate; the loss is zero for the correct patch and L for the other.

For each family, prior, overhead and menu, calculate:

- the minimum expected reading cost subject to zero repair error;
- the minimum expected reading cost plus error penalty for L = 4, 16 and 64.

The primary comparison is the full menu, uniform prior, h=1, zero error.
All other settings are declared sensitivity analyses, not independent trials.

Compare the exact optimum with (a) the current default reader request, entry at
depth 1, followed by optimal continuation; (b) depth 0 and depth 2 first, each
with optimal continuation; (c) all relevant leaves in one request followed by
optimal continuation; (d) the best fixed order of individual leaf reads, with
optimal stopping along that order; and (e) one-step value-of-information choice
for finite error penalties. Default-first controls apply only to the full menu.
The reader itself is not an action-selection policy: the forced first request is
the baseline policy being tested. Optimal continuation makes this a strong
baseline rather than an intentionally poor fallback schedule.

Enumerate every fixed leaf order (at most 120). The exact optimizer may choose
queries adaptively. For a posterior B, solve the finite Bellman recursion:

    V(B) = min(stop_loss(B), min_q [E(cost(q)|B) + E(V(B after q))]).

Only queries producing a strict posterior partition need consideration: a
positive-cost deterministic observation with no state change cannot improve a
policy. Zero-error stopping is allowed only when every remaining world accepts
the same patch. Use exact rational arithmetic, deterministic tie-breaking and
strictly smaller posterior supports for termination. No estimated probabilities.

## Verification and evidence

Independently verify optimal values by bottom-up dynamic programming over all
reachable posterior subsets, with separately implemented partitions. Check every
chosen query's Bellman equality and all alternative inequalities. Replay each
policy in every version and compare its terminal choice with executable patch
grades. Reconcile weighted costs, bytes, calls, error and objective exactly.

Tests must include zero-information individual parity observations, their joint
information, no-look cases at large cost, duplicate actions, skewed priors,
response metadata leakage, packet/CLI equivalence, and altered-source rejection.
Measure Shannon information about the repair separately from information about
the version. Do not present entropy reduction as decision value.

Save the protocol digest before the first comparison, input sources, reader
packets, adapted observations, executable grades, exact results, primary policy
trees and episode traces, source bindings and verifier output. Record failed
development checks and amendments instead of changing the design to remove a
negative result. Run required repository checks. Register the package and result
paths, update status/decisions, and write a dated finding with scope limitations.

Completion requires all three families, the actual reader comparison, an
independently checked exact optimum, executable repair grading, sensitivity
results, reproducible saved artifacts and the findings write-up. No provider
calls, live model allocation, generalized optimum, novelty or real-agent benefit
is implied by this experiment.
