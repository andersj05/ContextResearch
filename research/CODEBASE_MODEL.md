# Codebase evidence acquisition with incomplete retrieval and recovery

Draft 0.4, November 14, 2026. This is the canonical codebase-model entry point.
It now centers one exact result: **when should an investigator try incomplete,
cheap evidence probes before paying for reliable complete recovery?** Claim C83
records the result and its limits. The [draft 0.3 snapshot](CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md)
preserves the broader relation/evidence framework and P6-P8. The
[foundation](CODEBASE_EVIDENCE_MODEL_2026-11-13.md) preserves P1-P5 and C81.

The result is a restricted decision problem with an exact solution, derived
below and checked with rational arithmetic. It specializes established
sequential-testing ideas; no new general ordering principle, program analyzer,
calibrated extraction model or agent speedup is claimed. The
[source comparison](../sources/CODEBASE_RECOVERY_SOURCES_2026-11-14.md) makes the
closest mathematical and code-navigation precedents explicit.

## 1 The question and the limit of the answer

A graph-backed tool can cheaply return some required source evidence while
missing other items. An investigator can instead use a reliable, more expensive
recovery operation. Cheap retrieval is useful only if its expected avoided
recovery cost exceeds its own total cost. The order of probes matters because
a detected failure can make subsequent cheap probes pointless.

We make the sufficient-evidence condition operational by supplying the required
item list in the task. We use parity of freely varying source bits
as an authored task in which every listed item is necessary. This prevents a
partial packet from already solving the task. The model does not discover that
list from an issue description or infer that a real repair needs every item.
A real integration must justify those premises separately.

The main result gives the optimum over all adaptive, zero-error policies under
a specified probe/recovery interface, including immediate recovery. Its useful
prediction is a regime change as retrieval reliability, setup cost and recovery
cost vary. It can recommend bypassing the cheap interface entirely.

## 2 A finite evidence profile

Fix n >= 1 public evidence identifiers and payloads
\(x=(x_1,\ldots,x_n)\in\{0,1\}^n\). Every payload assignment is admissible.
The task is to return \(y(x)=x_1\oplus\cdots\oplus x_n\), with zero-one loss.
The same arguments apply to returning the entire tuple. Neither formulation
is a claim that ordinary repair is parity or requires a unique patch.

For each item, an availability indicator \(E_i\) is drawn once, with known
\(\Pr(E_i=1)=p_i\). The indicators are mutually independent and independent
of all payloads. Availability is a property of the attempted evidence channel,
not a probability that a returned assertion is true.
For a deterministic index on one fixed revision, availability is fixed. An
intermediate p_i would have to describe a declared distribution of tasks or
revisions, tool randomness, or uncertainty over availability; this draft does
not estimate such a distribution.

| Operation or resource | Exact contract |
|---|---|
| Initial information | The item list, n, costs, probabilities and task rule; no payload-dependent metadata |
| Open cheap interface | Pay b >= 0 once before any cheap probe; direct recovery avoids this cost |
| Probe i | Pay c_i > 0; receive exact x_i if E_i=1, otherwise the explicit erasure symbol \(\bot\) |
| Complete recovery | Pay F > 0 and receive all payloads exactly; available initially and after every history, at the same incremental price |
| Terminal action | Return a bit using only the accessible observations; correctness is required on every admissible payload and every positive-probability mask |
| State and reasoning | Full retained transcript and ideal computation; no edits, deadlines, hidden archives or additional source operations |

A probe may be used once; repeating it would reveal the same outcome. There is
no silent corruption, ambiguous binding, stale packet or unmarked omission in
this profile. Costs are in one declared synthetic scalar unit. Any lookup,
validation, delivery or reasoning costs claimed to be covered must be included
in b, c_i or F; the reference program does not measure bytes, tokens or dollars.

The fixed recovery price is a substantive restriction. Complete recovery does
not become cheaper after successful probes. Individual source reads, alternative
certificates, retries that change availability, and incremental reuse during
recovery change the access contract; Section 6 gives a concrete control.

### Information accounting and the completeness gate

Let K be the set of exact payloads observed so far. All worlds agreeing with
those values remain possible. An erasure constrains availability but leaves
both payload values possible. If any required bit is unobserved, flipping it
preserves every observation and flips the correct answer. Hence foundation P1
permits a zero-error terminal action exactly when all n bits have been obtained,
either through successful probes or complete recovery.

The gate is the explicit check that every required identifier has an exact
payload. It is executable because the task supplies the checklist and the
channel guarantees returned values. Checking identifiers alone cannot establish
the latter guarantee. A negative or empty candidate-graph query is not
implicitly an erasure certificate for an arbitrary behavioral assertion.

All public identifiers and version labels are identical across payload worlds.
No content hash, source body, world number or timing channel identifies the
hidden assignment. This ideal observation contract deliberately excludes a
finite lookup table from revision hashes to answers. A real transport must
account for every visible field; revision binding remains an engineering
requirement under the [general tool contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md).

## 3 Exact optimal task cost

For a permutation \(\pi\) of the required items, define

\[
P=\prod_{i=1}^n p_i,\qquad
G(\pi)=\sum_{j=1}^n c_{\pi(j)}\prod_{\ell<j}p_{\pi(\ell)}.
\]

P is the probability that the entire cheap certificate is obtainable.
G is the expected probe cost when probing in that order and stopping at the
first erasure. Neither quantity is average edge accuracy.

Formally, minimize worst-case-over-payload expected cost:
\(C^*=\inf_{\pi\text{ zero-error}}\sup_x\mathbb E_E[C_\pi(x,E)]\).
Expectation is over the availability mask and any independent policy coins.
The exhibited optimum has the same expected cost on every payload assignment.

**Proposition 9 (complete-recovery threshold).** Sort items in nondecreasing
order of \(c_i/(1-p_i)\), with p_i=1 placed last; ties are arbitrary. Call this
order \(\pi_*\). Under Section 2's contract, the minimum expected total cost
of any zero-error adaptive policy is

\[
\boxed{C^*=\min\{F,\ b+G(\pi_*)+(1-P)F\}.}
\]

One optimal policy recovers immediately if the first term is no larger.
Otherwise it opens the cheap interface, probes in order \(\pi_*\), recovers
immediately on the first erasure, and decodes after all probes succeed.
Source-independent randomization cannot improve this value.

Cheap probing is strictly advantageous exactly when

\[
\boxed{b+G(\pi_*)<PF.}
\]

If P>0 the break-even recovery price is \((b+G(\pi_*))/P\). If P=0 there is
no strict gain; if P=1 the comparison becomes b plus the sum of probe costs
versus F. Setup b is avoidable activation cost. An already-built index has
b=0 for a marginal warm-index comparison, with its earlier costs reported
separately. A homogeneous J-task workload comparing build-and-use on all J
tasks with recovery on all J tasks may allocate b=(B+U)/J for construction B
and total maintenance U. That allocation does not solve selective activation
on a heterogeneous workload or justify omitting unsuccessful tasks.

The ratio order and the expression G are classical series-system testing
results. The recovery term and bypass option are elementary consequences of
the declared access contract. This proposition is a checked specialization,
not a claim of mathematical priority. [@catay2008sequential]

## 4 Proof, including arbitrary adaptive policies

**Necessity of complete evidence.** The bit-flip argument in Section 2 shows
that a policy cannot answer after any strict subset of exact payloads. This
holds for every payload assignment, without choosing a payload distribution.

**Recovery after a miss.** Once a probe erases an item, that payload cannot be
obtained by any remaining cheap operation. Recovery is unavoidable. Since its
incremental cost remains F, every further positive-cost cheap probe can be
removed without harming correctness and while decreasing cost.

**Reduction to the remaining item set.** Before any erasure, observed payload
values do not change future availability probabilities, probe prices or the
need for every remaining bit. To make the minimax lower bound explicit, put a
uniform distribution on the payloads as a proof device. Worst-case expected
cost is at least this average cost. The unobserved payloads remain independent
uniform bits after each accessible history, so induction on the number of
untried items gives an optimal average continuation value depending only on
the remaining set S:

\[
V(\varnothing)=0,\qquad
V(S)=\min\left\{F,\min_{i\in S}
 [c_i+(1-p_i)F+p_iV(S\setminus\{i\})]\right\}.
\]

This is a decision argument, not an assumption that real task relevance is
independent of source values. It is true for this parity profile. At each
state a deterministic minimizing action exists, so independent randomization
cannot improve its average cost. The resulting policy ignores payload values
when choosing operations and attains the same cost for every payload. It
therefore attains the average lower bound also in the worst-case objective.
No empirical distribution of source values is being assumed.

**No useful successful prefix ending in voluntary recovery.** Choose such a
deterministic policy. If its all-success branch voluntarily recovers before
obtaining all items, it recovers on every branch: either at an earlier erasure
or after that prefix. Its total expected cost is F plus positive probe costs.
Immediate recovery dominates it. Thus an optimal policy either recovers
initially, or follows a complete permutation on its all-success branch and
recovers at the first miss. Histories along this branch need not be enumerated
by payload because the preceding induction already removed their influence.

**Cost and order.** A probe at position j is reached precisely when all earlier
probes succeeded, giving G. Recovery occurs precisely when at least one item
erases, with probability 1-P, independent of the order. Swapping adjacent i,j
changes their conditional expected probe cost by

\[
c_i+p_i c_j-(c_j+p_j c_i)=c_i(1-p_j)-c_j(1-p_i).
\]

The probability of reaching the suffix and its remaining cost are unchanged.
Repeated exchanges give the ratio order; p_i=1 items can be placed last by
the same inequality. Add b for opening the interface and compare with direct
recovery. This proves the formula and its threshold.

## 5 Worked example and a negative regime

Take the following authored requirements. Item labels do not reveal payloads.

| Item | Exact-return probability p_i | Probe cost c_i | c_i/(1-p_i) |
|---|---:|---:|---:|
| A | 9/10 | 1 | 10 |
| B | 1/2 | 2 | 4 |
| C | 4/5 | 1 | 5 |

The optimal order is B, C, A. It first tries the relatively inexpensive way
to discover that the cheap route cannot finish, rather than ranking only by
probability of success. Here P=9/25 and G=29/10. With b=1/2, the recovery
threshold is 85/9, approximately 9.444 synthetic cost units.

| Recovery price | Probe-then-recover cost | Optimal choice and cost |
|---|---:|---|
| F=12 | 277/25 = 11.08 | Probe B,C,A, with immediate recovery on a miss |
| F=6 | 181/25 = 7.24 | Recover directly, cost 6 |
| F=85/9 | 85/9 | Tie; direct recovery avoids unnecessary operations |

Both strategies are correct under the contract. The improvement concerns
expected cost over availability masks, not a change in task accuracy.

For n equal-cost items with probability p in (0,1),
\(G=c(1-p^n)/(1-p)\) and P=p^n. The break-even F is
\([b+c(1-p^n)/(1-p)]/p^n\). As the number of indispensable items grows,
whole-certificate availability can decay rapidly even though each item has
the same favorable marginal probability. This is an elementary consequence
of the independence model, not an empirical repository-scaling law.

## 6 What breaks or changes the result

**Correlated extraction failures.** With two unit-cost probes, marginal
p_1=p_2=1/2, b=0 and F=4, independent availability gives C*=4. If both items
are available together with probability 1/2 and both missing otherwise, trying
the probes costs 1+1/2+(1/2)4=7/2, below direct recovery. Mutually exclusive
availability gives no complete cheap certificate and direct recovery is
optimal. The marginals are identical in all three cases. Products of edge
confidence scores cannot replace an actual joint availability model.

**Silently wrong evidence.** The two-item source (0,1) has parity 1. A packet
that incorrectly returns (1,1) passes a presence-only gate and gives parity 0.
The theorem requires exact returns or detectable erasures; a heuristic resolver
with unmarked false positives does not satisfy it. There is no claimed generic
method here for recognizing that a real repair has enough evidence.

**Individual recovery instead of complete recovery.** Replace the full action
with separate exact reads of cost r_i, available initially or after a miss.
Each item can independently use an exact read or try its cheap probe first.
Under the same independence and all-required task assumptions, the optimum is

\[
\min\left\{\sum_i r_i,\ b+\sum_i\min[r_i,c_i+(1-p_i)r_i]\right\}.
\]

Each item's read is unavoidable unless its probe succeeds; no other item's
observations alter that choice, proving the separable expression. The ordering
benefit disappears. For the example with every r_i=3, the optimum is 32/5=6.4,
compared with 11.08 under the full-recovery-only interface. This is a different
operation menu, not a counterexample to Proposition 9. Providing both menus
at once creates a further optimization problem not solved by either formula.

**Unknown requirements or alternative certificates.** Search for the item list,
multiple acceptable repairs, early decisive values, alias uncertainty and task
interpretation can all invalidate the all-required reduction. The broader
framework permits those cases; this result does not solve them. Fixed batch
calls, shared overhead, deadlines, changing source and bounded agent memory
also need their own policy models.

## 7 Connection to code relations and repeated compression

The versioned typed relations, warranted assertions, possible-world semantics,
compatible path witnesses and positive-query bounds of
[draft 0.3](CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md) remain the background model.
A practical evidence item might be a source-bound registration tuple, a
particular assignment or a trace fact. Relation queries can propose where to
look; they do not establish the task's required checklist or exact-return law.

Proposition 9 is representation-agnostic: two interfaces with the same
checklist, availability law and prices have the same optimum, whether they
use a graph, a symbol index or direct source lookup. A graph-specific benefit
would require evidence that its structure changes those costs, availability
or the requirements-discovery problem. The theorem supplies a comparison
criterion; it does not supply that empirical premise.

The [tool contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md) continue to distinguish
analysis coverage, output truncation, provenance and behavioral scope. The
[walkthroughs](CODEBASE_MODEL_WALKTHROUGHS.md) motivate candidate requirements,
not calibrated p_i values or proofs that each listed source item is necessary.
No new agent tool is introduced by this draft.

The concrete result concerns recoverable information. If compression removes a
payload from agent state while its source remains accessible, it can increase
future acquisition cost without permanently destroying the information.
Transient observations with no recovery channel require a different contract.
The manuscript's irreversible bit-bottleneck results do not automatically
apply to source retrieval.

Any extension across compaction must describe the retained state, remembered
availability outcomes, pointer/revision metadata and permitted recovery
channels. Previously observed erasures are not fresh independent coin flips;
known successful availability can also change the conditional law of a reread.
Information-state theory supplies relevant foundations for history compression
and future decision value. Only its abstract-level connection is used here;
no bound from that work is imported. [@subramanian2022information]

## 8 Literature comparison and contribution boundary

| Prior work | What is established there | Consequence for this draft |
|---|---|---|
| Sequential series testing [@catay2008sequential] | Expected prefix-weighted testing cost and the c/(1-p) interchange rule | Attribute the ordering; present Proposition 9 as a recovery specialization |
| Decision-tree complexity [@buhrman2002decisiontrees] | Query/certificate complexity and adaptivity | The indistinguishability proof uses established reasoning |
| CPGs [@yamaguchi2014cpg] and demand analysis [@horwitz1995demand] | Typed program representations, traversal and selective analysis | Graph structure and task-directed analysis are prior art |
| Provenance and certain answers [@green2007provenance; @libkin2014certain] | Conjunctive/alternative evidence and incomplete-information semantics | The general knowledge framework has established foundations |
| RepoGraph and CodexGraph [@ouyang2025repograph; @liu2025codexgraph] | Repository graphs, agent retrieval and structured graph queries | A shared graph schema and agent interface are not a contribution by themselves |
| LocAgent [@chen2025locagent] | Entity search, typed directional traversal and detailed source retrieval | Strong search/indexing plus graph tools are required comparison baselines |
| GraphCoder [@liu2024graphcoder] | Dependency context graphs, slicing and coarse-to-fine retrieval | Selective structural context has direct precedent |
| CodePlan [@bairi2023codeplan] | Dependency-guided edits, impact analysis and incremental maintenance | Revision-aware graph-guided editing is an existing systems direction |

The bounded [reading record](../sources/CODEBASE_RECOVERY_SOURCES_2026-11-14.md)
identifies sections, versions and metadata sources. No external benchmarks were
replicated. The scientific deliverable here is an explicitly scoped,
reproducible cost result with adverse controls. Neither its general mechanism
nor the classical ingredients are claimed novel. Realistic requirement discovery,
probability estimation and benefit from evidence contracts remain open.

## 9 Executable checks and remaining gates

The [reference package](../experiments/dependency_memory/codebase_recovery_model/README.md)
and [frozen protocol](../experiments/dependency_memory/codebase_recovery_model/PROTOCOL.md)
use rational arithmetic and separate formulations. The
[saved report](../experiments/dependency_memory/results/codebase_recovery_model_2026-11-14/verification.json)
checks 1,554 parameter vectors, 9,324 recovery/setup configurations and 336
full-world decision problems. The latter solver permits arbitrary probe choices,
value-dependent histories, recovery at every step and probes after erasure;
it does not assume the theorem's state reduction or ordering. The exhibited
three-item policy is correct on all 64 payload/mask combinations. Twelve focused
tests include missing evidence, correlation, silent corruption and a changed
recovery interface. These are authored finite objects, not independent trials.

Section 4's general argument covers arbitrary finite n under the contract;
finite enumeration does not certify a real extractor or the general proof
externally. The earlier relation-query package and its saved checks are
unchanged. Its exhaustive lineage/path enumeration remains a reference
semantics, not a scalable production query engine.

The next implementation gate is one source profile with an explicit required
checklist, literal revision-bound evidence, detectable failure and a measured
recovery alternative. Evaluate unknown seed discovery separately rather than
hiding it inside supplied identifiers. Estimate whole-certificate availability,
include correlated/unsupported cases, and compare full local reads and strong
indexed search under the same operation menu. An end-to-end agent study still
needs its own frozen task, model, budget, access and accounting contract.

The current revision adds no provider calls, model outcomes, production
performance claim or reopened historical allocation. See the
[verification record](../experiments/dependency_memory/results/codebase_recovery_model_2026-11-14/VALIDATION.md)
for completed repository checks and any retained failures.
