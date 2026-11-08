# From a promising helper comparison to a practical tool test

November 8 UTC, 2026. Research design and bounded literature reading. The
[four-arm transfer allocation](../experiments/dependency_memory/native_tool_transfer/PROTOCOL.md)
was frozen after qualification, before any native coding results. C79 remains a
selected development result against a prescribed-use reader.

The useful claim would be that a tool helps an agent finish real repairs with
better quality or lower complete cost than its ordinary tools. Giving the
agent a more sophisticated menu is not sufficient evidence. We need to measure
whether it uses that menu, whether the returned evidence changes the repair,
and whether the resulting benefit pays for reading and choosing the tool.

## What information is actually new?

When both agents can read the same repository, our static reader does not
create new facts about that repository. Its potential contribution is reducing
the work required to locate, combine and interpret facts. The relevant resource
constraints include model attention, serial tool calls, source interpretation,
indexing and testing. A lossless or more informative response need not be easier
for a bounded agent to use.

An elementary observation makes the distinction precise. If an ideal policy
can ignore a newly available tool, and merely offering it has zero overhead,
the old policy remains feasible: the optimal attainable cost cannot increase.
This does **not** say the policy implemented by a particular model improves.
Additional instructions, choice errors, misleading rankings and tool latency
can all make its measured performance worse. The experiment studies that
implemented behavior, including voluntary nonuse.

## Decision loss, uncertainty and the controller

The [existing theoretical note](DECISION_THEORY_FOR_CODEBASE_TOOLS_2026-11-06.md)
uses expected decision loss plus observation cost. A query has value when its
possible answers improve the eventual repair decision enough to pay for it.
Entropy reduction about an irrelevant property need not have that value.
Complementary observations can require a joint query or lookahead. These are
established decision-theoretic ideas, not novelty claims for our tools.

The current source bundle approximates this ideal with source length,
estimated later reading and an uncovered-evidence score. That score is not a
calibrated probability or expected repair loss. We therefore freeze the same
view menu and remove only its evidence penalty in the cost arm. If quality
differs, that comparison can inform the penalty's practical value under this
allocation. It cannot validate the heuristic as a general Bayesian model.

The analysis also avoids hiding preferences in one arbitrary scalar. It reports
repair quality, tokens and time separately. As a sensitivity diagnostic, let
`delta_tokens` be treatment minus baseline tokens and `delta_failures` the same
difference in failed episodes. The treatment is preferred under the illustrative
token-valued loss exactly when

```text
delta_tokens + lambda * delta_failures <= 0, with lambda >= 0.
```

The implementation reports the corresponding interval for lambda. This is
arithmetic on measured outcomes, not an estimate of the real cost of a defect.
Unmeasured human review, severity, maintenance and deployment failures remain
outside this experiment.

## What would justify a learned objective?

[Callaway et al., version 3](https://arxiv.org/abs/1711.06892v3), Sections 2-3,
learns a compact approximation to computation value from decision-relevant
information features and cost. Its model separates deciding from acquiring
evidence and includes a stop action. This is a useful precedent for replacing
our hand-set penalty with calibrated selection. Its assumptions about beliefs,
utilities and observation transitions do not automatically hold for a coding
model; we have not reproduced its experiments or transferred its guarantees.

Our next calibration experiment would require outcomes under alternative views
at comparable decision states. Final successful trajectories alone cannot tell
us whether an omitted view would have helped. A prospective design should assign
views before continuation, preserve the same task/source state, charge all
selection overhead and evaluate full repairs. It should split by repository or
task family before fitting weights and keep evaluation tasks out of fitting.
This is an unperformed design, not additional evidence from the 64-run study.

The target would be **expected reduction in eventual repair loss per acquisition
cost**, with stopping or an ordinary read retained as explicit alternatives.
Reduction in uncertainty is useful only to the extent it predicts a better
decision. For example, a detailed account of unrelated logging can be highly
informative and still fail to distinguish two competing serialization fixes.
Conversely, two short observations of shared storage can jointly distinguish
the repairs even when each is insufficient alone. This motivates candidate
bundles and the separate shared-state view without claiming optimality.

Recoverable source also differs from information already in the current context.
The static tool adds no new repository fact relative to the complete checkout,
but it can reveal an unknown fact to the agent cheaply. A decision model must
therefore condition on the declared observation history and access costs, not
silently assume the agent has already read and understood every source file.
Opaque provider state is still an unmeasured part of the implemented agent;
our returned-range ledger is not a complete record of what the model knows.

## Existing evidence changes the research question

[SWE-agent, version 3](https://arxiv.org/html/2405.15793v3), Sections 4-5.1,
already studies agent interfaces against a shell baseline and ablates search,
editing and source-view sizes. Its iterative search variant performs worse
than its no-search variant. The lesson for our design is that a plausible
extra operation can induce costly behavior. Those historical models and
interfaces do not establish gains against this study's native baseline.

[Agentless, version 2](https://arxiv.org/html/2407.01489v2), Sections 3.1,
3.3 and 5.2, combines staged localization, source skeletons, patch candidates
and testing. It separately examines representation and validation choices.
Its generated reproduction tests are filtered by actual execution, yet its
test-quality analysis still finds limitations. This supports treating our
regression witness as evidence about a test, not a correctness oracle.

These bounded readings establish prior art for tool interfaces, structured
source representations and executed reproduction tests. We have not reproduced
their results, audited their complete implementations or established priority
for our combination. Current leaderboard or product superiority is not claimed.

## The next measurements

The frozen allocation has eight new tasks and two trajectories per arm:
ordinary native tools, optional existing reader, optional cost-only bundle,
and optional bundle with the evidence penalty. It separates three questions:

1. Does optional tool availability improve the whole episode over ordinary tools?
2. Does the complete-root interface improve over the existing reader?
3. Within the new interface, does the quality term improve over cost selection?

The first is the primary question. The frozen named contrasts include both
helper controls against native, and bundle against cost. Comparing bundle
against reader is an explicitly secondary descriptive inspection; it must not
replace the primary contrast after seeing outcomes. Nonusers remain in their
assigned arm. All failures count, and missing usage prevents a gain claim.

The separate tool-development candidate is a **shared-state view**: show methods
that read or modify the same instance fields, plus references to inherited
storage operations. Call graphs alone can miss these relationships. This is a
hypothesis motivated by the earlier TOMLKit state-consistency repairs, not by
new native outcomes. Its [implemented prototype](../experiments/dependency_memory/shared_state/README.md)
passes ten authored checks. Applying it to all 42 earlier C79 requested roots
returns 30 supported views; 25 expose candidate methods absent from direct call
links. Independent archive inspection verifies 699 returned lines. These are
offline exposure and fidelity observations, not repair gains. It is excluded
from the frozen transfer allocation and needs its own subsequent efficacy test.

## Separate adoption from source-view value

Later November 8 development checkpoint: the first two tasks' eight native
repairs pass, and all six helper-enabled identities are nonusers. This partial
observation is not a gain result or a reason to replace the remaining allocation.
It motivates examining delivery separately. The
[MCP adapter](../experiments/dependency_memory/navigation_mcp/README.md) now passes
13 authored checks, including actual SDK stdio calls, with zero native model
calls. It remains excluded from the current experiment.

A future availability comparison should retain ordinary tools as a control
and count every assigned task, including nonusers. Optional CLI and optional
MCP delivery can then be compared while holding the source policy fixed.
The treatment includes discoverability, schema/instruction overhead, startup,
call syntax and response framing. Our current CLI also has a visible state
file, whereas the MCP prototype keeps its returned-range ledger in process
memory. Align that access or explicitly report it as another difference. A
similar source packet alone does not make the interfaces informationally
identical. Keep shared-state discovery disabled when testing delivery of the
existing two-operation interface.

To calibrate source views, a separate possible design randomizes the view only
after the first eligible read request. Before that point, every episode would
have the same interface, instructions and visible configuration, with no exposed
assignment. Record the requested symbols, question, source revision and other
allowed pre-request features, then assign one of the feasible views using a
declared randomization rule. Evaluate the remaining whole repair and its costs.
This makes the first request precede the source-view treatment; it does not
require replaying inaccessible hidden model state. It is a proposal, not a
tested protocol or a new model allocation.

That design answers a narrower question about episodes reaching the read
decision. It cannot replace the all-task availability estimate. Later tool
use, additional reads and tests are treatment consequences and belong in cost
and outcome accounting; selecting only successful or frequent users would
change the population again. Unused tasks stay visible in the adoption report.

Known assignment probabilities and held-out repositories would support fitting
and checking an empirical repair-loss/cost model. The features must exist before
the decision; trusted test outcomes and reference patches cannot enter the
selector at runtime. Actual stochastic model behavior, missing responses and
repeat clustering still limit inference. The resulting predictor would target
the tested agent and task distribution, not universal information value.
Until such calibration exists, 1800 times the uncovered-evidence score remains
an engineering heuristic, and reduced entropy remains distinct from better
repair decisions.

## Delivery qualification does not calibrate the objective

The later November 8 [MCP connection check](../experiments/dependency_memory/results/navigation_mcp_development_2026-11-08/README.md)
now verifies native-client discovery and direct source calls without a model
turn. It exposes a lifecycle issue absent from the single-server SDK check:
multiple server instances need separate journals and range ledgers. Twenty-five
local checks pass after that correction. This makes a future treatment concrete;
it does not add repair evidence to the frozen CLI comparison.

The comparison later closes under its frozen accounting rule: 25 admitted
repairs, 24 known completions, 23 passing saved patches and 39 never admitted.
All 19 helper-enabled identities have zero recorded calls. Its
[closure](../experiments/dependency_memory/results/native_tool_transfer_2026-11-08/closure.json)
retains the incomplete population and missing usage. It supplies no observations
of the optimizer choosing useful source. A native-versus-helper difference could include changed
instructions and stochastic trajectories; it cannot by itself credit a view
that was never returned. Likewise, nonuser outcomes do not tell us how to fit
the evidence penalty conditional on a read decision.

For a subsequent source-policy test, hold delivery and descriptions fixed across
reader, cost and quality policies. If optional adoption remains absent, changing
the weight cannot repair that delivery failure. First establish whether the
interface is chosen and operates correctly; then test whole-repair benefit
without excluding nonusers. A required-call diagnostic can investigate source
content, but must be named separately from voluntary adoption.

The proposed first-read calibration has a useful operational consequence: the
randomized view must be assigned after the qualifying request arrives, rather
than exposing the policy in startup configuration. Record what made that request
eligible and charge candidate generation and logging in every compared arm.
Evaluate the remaining repair, including compensating reads and tests. A view
that saves initial bytes but causes more investigation or a regression has not
improved the intended objective. This remains an unperformed design; no new
model allocation or learned repair-loss estimate is claimed.

## Qualification checkpoint and the next comparison

The later [concurrent Windows qualification](../experiments/dependency_memory/results/navigation_mcp_development_2026-11-08/SANDBOX_ATTEMPTS.md)
passes five simultaneous actor/server inspections and four direct native
source calls. It required a separate serial stdio loop because the default
Python event loop stalled while creating a local socket pair under the tested
network-disabled MXC profile. All failures remain retained. This changes the
delivery implementation, not the source-policy objective or its evidence base.

The immediate [authored smoke](../experiments/dependency_memory/navigation_mcp_smoke/PROTOCOL.md)
uses one required-use coding identity. It checks whether model-initiated MCP
calls, exact source packets and an independently graded production repair work
together. It cannot estimate optional adoption or a treatment effect.

If that compatibility check succeeds, the next useful fresh-task comparison
should keep the same MCP catalog, descriptions, journal isolation and runtime
for reader, cost and bundle policies, with ordinary native tools as a separate
control. Treat nonuse as an outcome of availability. The source policies stay
frozen before task intake, and eligibility must depend on source provenance and
base/reference test qualification rather than selector output or agent success.
The quality-term contrast remains bundle versus cost; bundle versus reader
tests a larger interface/menu change. A gain over native requires counting the
MCP startup, schema, selection, reading, testing and unsuccessful work.

Matched budget limits also define the practical question. If a task times out,
retain its patch, terminal status and any missing usage. A later protocol can
prospectively continue other assigned identities while withholding complete-cost
claims, but cannot retroactively reopen the stopped C80 allocation. Decide that
rule, the finite cohort and the gain thresholds before intake. No such future
task allocation is frozen by this design discussion.
