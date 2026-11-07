# What optimal inspection teaches us about codebase tools

November 6, 2026. Exact results for three authored Python families and a declared
query menu; no language-model runs.

**Choosing the query and its size matters, and the cheapest choice changes with
call overhead.** In the primary zero-error comparison, the exact policy uses a
compact batch of source definitions. It costs 21.49% less than the current
reader's default request for routed configuration, 19.65% less for an adapter
repair, and exactly the same for a local setting. All 72 versions are repaired
correctly by both policies. These are synthetic reading-cost reductions, not
measured token savings or improvements in Codex performance.

The result supports continuing this research direction. It also narrows the next
question: can a practical controller select useful source bundles and decide when
another round trip is worthwhile, without already knowing the finite task model?

## What we built and compared

The [experiment](../experiments/dependency_memory/codebase_policy/README.md)
contains actual Python repositories with an incomplete function and two possible
repairs. The task families are:

| Family | Versions | Information needed for the repair |
|---|---:|---|
| Routed configuration | 64 | Which of four backends is selected, and that backend's batch limit |
| Adapter parity | 4 | The combined polarities of two endpoints, determining whether to invert a bit |
| Local setting | 4 | One feature setting; an unrelated setting varies independently |

Every version is enumerated. The grader executes the incomplete function and
both candidate patches in a fresh Python interpreter. The original fails, and
exactly one candidate passes on the entire declared input domain. Policy outputs
are checked against those execution results.

The source packets come from the unchanged November 5 context reader. Its default
request is the entry definition at depth 1, with the ordinary 12,000-byte cap and
12-definition limit. Alternative requests use the same tool: individual leaves,
different depths, or multiple definitions together. Nothing in this experiment
adds a model capable of inferring which files matter.

The optimal policy knows the possible versions and their prior probabilities,
but does not know which version it is inspecting. It chooses queries from its
observations. The baseline makes the default reader request first, then receives
the same optimal continuation. This is a comparison with a specified use of the
reader, not a measurement of how Codex would choose to use it.

Each query costs **h + complete response bytes / 1000** synthetic units. The
primary comparison sets h=1, uses uniform version probabilities and requires
zero repair error. JSON overhead is included. The study also varies overhead,
the prior, the permitted query menu and the penalty for an incorrect repair.
The [protocol](../experiments/dependency_memory/codebase_policy/PROTOCOL.md) was
frozen before running the comparison.

## Primary results

| Family | Default reader bytes | Optimal bytes | Default cost | Optimal cost | Cost reduction |
|---|---:|---:|---:|---:|---:|
| Routed configuration | 3,495 | 2,529 | 4.495 | 3.529 | 21.49% |
| Adapter parity | 1,769 | 1,225 | 2.769 | 2.225 | 19.65% |
| Local setting | 844 | 844 | 1.844 | 1.844 | 0% |

Both methods make one query and have zero error in these primary cases. The
best single bundle matches the exact optimum. Thus the primary gains come from
the content of the request, not a sophisticated adaptive sequence. Given the
public family semantics, the entry function and its import scaffolding are
unnecessary for deciding between the two known repairs. The compact bundle
excludes that material while retaining the needed leaf definitions.

This is a useful boundary on the result: a real agent might need the omitted
entry function to understand the task or discover those leaves. That discovery
and interpretation work is provided by the finite model here. The experiment
does not establish that our existing tool can automatically obtain these gains
on an unfamiliar repository.

## When adaptive reading helps

For routed configuration with h=0, the optimum asks for the route and then asks
only for the selected backend. It reads 1,759 bytes in two calls. The default
reader reads 3,495 bytes; the full leaf bundle reads 2,529 bytes.

A fresh-read demonstration on an actual checkout proceeds as follows:

    64 possible versions
      read selected_route: route 3
    16 possible versions
      read configured_value_3: value 20
     8 possible versions, all requiring the same repair
      choose return 20; executable repair passes

The policy can finish while three unrelated backend values remain unknown.
Its goal is a correct repair, not reconstructing the entire repository.

At h=1, that same two-query strategy costs 3.759, while the single bundle costs
3.529. Paying for the extra round trip outweighs its smaller response volume.
The choice therefore depends on the resource being priced. Fewer bytes and
fewer calls are different advantages.

The restricted atomic menu makes the adaptive comparison explicit. With h=1
and zero error, the optimal route-dependent policy costs 3.759 and makes two
calls. Even the best fixed ordering of all leaf reads costs 6.6075 and averages
3.5 calls, with the same terminal correctness. That fixed-order baseline is
chosen by exhaustively checking all 120 leaf permutations and their best
stopping rules. Once the bundle is available, it is cheaper than either at h=1.

## Why one-step information value can fail

In the uniform adapter family, the correct repair is the XOR of two independent
bits. Either bit alone supplies zero information about the repair; together they
supply one bit. Each individual read does reveal information about the version,
which is a different quantity.

With only atomic reads, h=1 and an error penalty of 16, a one-step policy chooses
not to inspect: neither first read immediately improves its terminal decision.
It guesses and is wrong on half the versions, for expected loss 8. The optimal
two-read policy has no errors and costs 3.706.

When a combined view is allowed, the same one-step policy selects it and matches
the optimum at 2.225. This illustrates an interaction between tool construction
and policy difficulty: exposing a useful combined observation can make a simple
decision rule effective. It does not establish that bundling always helps or
that greedy policies generally fail.

## Cases where more inspection is not worthwhile

The local-setting task provides no primary improvement: the default view is
already optimal in cost. With finite error penalties, some high-cost settings
favor acting without a read. For example, routed configuration with the skewed
prior, h=4 and penalty 4 chooses the more probable repair without inspecting.
Its error is 1/8 and expected objective is 0.5. The zero-error experiment never
allows that tradeoff.

These outcomes are part of the saved comparison, rather than excluded as
uninteresting cases. They show why a policy needs an explicit correctness
requirement or error cost.

## A finite-experiment information leak

The original tool returns repository and file hashes. In a known finite
population, a lookup table can identify an entire version from its repository
hash. On the routed task, the entry-only query has identical source in all 64
versions but returns 64 distinct repository hashes. Treating that as ordinary
source information would invalidate the intended comparison.

A shared adapter therefore removes those hashes and global index statistics
from every policy's observation. Source, locations, warnings and continuation
fields remain, and the full adapted response is charged. Canonical original
packets retain the metadata for audit. This is a correction to this finite
experiment's information contract, not a recommendation to remove useful
version hashes from ordinary coding tools.

## What is proved and what was executed

The [model note](../experiments/dependency_memory/codebase_policy/MODEL.md)
derives a finite Bellman recursion. After a transcript, the posterior consists
of all versions compatible with the returned packets. A useful query strictly
partitions that set. Exact rational arithmetic finds the cheapest remaining
policy, and a separately implemented bottom-up calculation checks its values
and chosen actions.

The saved evidence covers 72 versions, 620 reader packets, 144 declared
configurations and 684 policy comparisons. The verifier checks 20,016 posterior
states and 87,864 alternative action values across that grid. States and versions
recur across configurations; these are not independent samples. Both candidate
patches are executed for each version, and policy outcomes are reconciled with
those grades. Sixteen focused invariant and integration tests pass.

This applies established Bayesian decision principles, including the distinction
between a decision and the investigations performed before it. The theoretical
background is [Hay et al., Selecting Computations](https://proceedings.mlr.press/r10/hay12a.html).
No novelty or unrestricted tool-design optimum is claimed.

## What we should build next

The strongest next prototype is a controller that can choose between an initial
bundle and a sequence of narrow reads using task evidence and an explicit query
cost. Its difficult part is estimating useful dependencies and likely future
queries on unfamiliar code. Our current finite optimizer receives that model
in advance; preparing the model and solving it are offline costs, not savings
included in the primary metric.

A next experiment should preserve ordinary source access and compare the fixed
reader, a simple bundle heuristic, and an adaptive controller on fresh tasks.
Charge discovery, indexing, controller computation, model calls, rereads and
repair work. The present results justify testing those choices and provide an
exact calibration reference; they do not establish real-agent efficacy.

## Reproduce and inspect

From the repository root:

```powershell
python -m experiments.dependency_memory.codebase_policy.run --check
python scripts/demo_codebase_policy.py --family route --overhead 0
python scripts/demo_codebase_policy.py --family route --overhead 1
python scripts/demo_codebase_policy.py --family parity --menu atomic --penalty 16
```

Read the [saved evidence guide](../experiments/dependency_memory/results/codebase_policy_2026-11-06/README.md)
for the complete numeric report, policy trees, individual transcripts, executable
grades and provenance. The demo makes fresh reader calls and executes the chosen
patch in memory without editing the checkout. It rejects codebases outside the
frozen population.
