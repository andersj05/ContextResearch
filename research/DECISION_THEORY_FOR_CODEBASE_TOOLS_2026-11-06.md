# Decision theory and information theory for codebase tools

November 6, 2026. Research design extending the five implemented navigation
tools. Proposed capabilities below are not new implementations or model results.

**Same-day practical follow-up:** a first controller and its fresh-task comparison
are now complete; see the [separate findings](CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md).
Across eight selected tasks and 24 native Codex episodes, the current reader
passes 6/8 trusted suites and fixed batching and adaptive selection each pass
5/8. Adaptive uses 18.73% more reported tokens and 13.17% more agent time, although
its uncached-input-plus-output total is lower. This does not establish practical
improvement. Every narrow adaptive view was forced by the available candidates
or byte allowance, and each episode had only one successful helper read. These
limits reinforce the distinction below between constructing useful views and
optimizing a policy over those views. The broader capabilities and evaluations
proposed in this design note remain proposals.

The useful research question is: **what information should a coding agent obtain,
in what form and order, to complete its task correctly at the lowest total
cost?** This gives tool design a measurable objective. A tool can improve the
workflow by locating evidence, preserving a critical relationship, avoiding a
second round trip, or making an observation easier for the agent to interpret.

Decision theory tells us which investigation is worth doing. Information theory
helps characterize what a compact response must preserve. Tool construction
connects them: the interface determines which investigations are available and
how much reasoning the agent must do to use their results.

**Start with a coding decision.** Suppose a request fails after an API upgrade.
The agent has three plausible explanations: the caller passes the wrong units,
the callee changed its default, or a configuration flag selects another path.
Reading every nearby function could reveal many details without distinguishing
these explanations. A useful tool might instead return the call site, parameter
contract and relevant configuration together, with links to their exact source.

After that observation, the useful next action might be a targeted test, a
further source read or an edit. The appropriate amount of context changes as
the agent learns. The same function can deserve a short signature while locating
code, a complete body while repairing it, and its callers while checking impact.

**Separate interface design from query selection.** There are two optimization
problems, and a strong evaluation should distinguish them.

| Level | Choice | Example |
|---|---|---|
| Tool construction | Which views, bundles, budgets and continuation operations exist? | Offer the caller, callee and shared contract as one source packet. |
| Tool use | Which available view should the agent request now? | Inspect the configuration first, then read only the selected backend. |

An excellent policy cannot request a missing view. Conversely, a helpful view
may let a simple policy perform well. Our existing reader already accepts
different depths and multiple targets; the next step is to give those choices
a principled selection rule and, where needed, add useful compound views.

For a fixed task distribution, permitted source access and downstream agent,
write the design objective schematically as:

```text
choose tool design theta and query policy pi to minimize
    E[terminal task loss + weighted resource costs]

subject to declared correctness, access and episode-budget constraints.
```

The resource ledger should separately retain provider usage, elapsed time,
tool execution, indexing and controller computation. Any scalar weighting is
an explicit choice, with sensitivity analysis. A dollar estimate needs observed
prices or billing; response bytes are not tokens. Repository indexing can read
the entire source internally even when the model receives a small packet, so
that work belongs in the accounting.

**Value information by the decision it could change.** Let H be the agent's
available observations, W the unknown task-relevant state, a a candidate coding
decision, and L(a,W) its loss. In a declared Bayesian model, the risk of acting
now is:

```text
R(H) = min_a E[L(a,W) | H].

One-step value of query q =
    R(H) - E[R(H plus the response to q) | H] - cost(q).
```

This is a useful ideal: read when the expected decision improvement pays for
the investigation. The general metalevel decision framework is established
prior work. [Hay et al., Selecting Computations](https://arxiv.org/pdf/1207.5879)
distinguish the choice of a real action from the choice of computations that
help select it, and discuss the limitations of a one-step approximation.

For code, query value may include identifying a later useful query. A routing
table can matter because it tells us which implementation to inspect, even if
it does not immediately determine a repair. A finite inspection model can use
the multistep recursion:

```text
V(H) = min(
    R(H),
    min_q { E[cost(q,W) | H] + E[V(H plus response(q,W)) | H] }
).
```

This expression assumes a sufficient history and a declared observation model;
it is not a ready-made algorithm for an unfamiliar repository. Real coding
also changes the source and executes tests. A practical controller must track
the working revision, invalidate stale evidence and approximate the value of
future observations. Arbitrary similarity scores must not be presented as
calibrated probabilities of need or correctness.

**Information theory gives us the right compression target.** Let X represent
the available repository evidence, Z a tool response, and Y the behavior or
distinction the current task needs. The information bottleneck framework trades
compression of X against preservation of information about Y. Its classical
objective is I(X;Z) - beta I(Z;Y), under a specified joint distribution.
[Tishby, Pereira and Bialek](https://arxiv.org/html/physics/0004057v1), Section 3.1,
provide this formulation. Estimating that distribution is a separate problem.

For our tools, this motivates a practical question: **can we reduce the response
while preserving the evidence that changes the repair, test or verification
decision?** A useful distortion measure is downstream task loss. A missing unit
conversion can be much more damaging than many omitted comments, despite being
shorter. Text similarity to the full file would not express that difference.

We should measure response length and task outcomes directly before trying to
estimate mutual information over natural code. Shannon information is defined
over a distribution, not by assigning an arbitrary number of bits to one source
snippet. A response containing fewer tokens is not automatically more useful.
It must also be interpretable by the actual agent: an exact but opaque encoding
could preserve information while making the coding task harder.

**Relationships can be the valuable information.** Consider a producer emitting
milliseconds and a consumer expecting seconds. Showing either implementation
alone may leave the integration error ambiguous. Showing the two contracts and
the connecting call makes their mismatch visible. This is a proposed real-code
analogue of the complementary-information example in our finite study.

There, two independent bits jointly determine a repair through XOR. Either
bit alone has zero information about the repair; together they identify it.
A one-step rule using only individual reads can therefore stop too early.
Exposing their joint view makes the useful investigation available as one action.
The [saved finding](CODEBASE_POLICY_FINDINGS_2026-11-06.md) gives the precise
finite assumptions and exact comparison.

That suggests constructing bundles around interfaces and shared obligations:
caller and callee; serializer and deserializer; schema and validator; resource
acquisition and cleanup. Static edges can propose these bundles. Their absence
does not prove that two pieces of code are independent, and dynamic dispatch
must remain visible as unresolved evidence.

Greedy selection has guarantees under specific diminishing-returns conditions,
including adaptive submodularity. Those conditions need justification for the
chosen objective. Complementary evidence gives us a reason to test joint views
and short lookahead rather than assume such a guarantee for code navigation.
See [Golovin and Krause, revised version 5](https://arxiv.org/html/1003.3967v5),
Introduction and Section 3. This is a design caution, not a new impossibility
result about coding agents.

**Apply this to the five existing tools.** The current commands are documented
in the [prototype guide](../experiments/dependency_memory/code_navigation/README.md).
The following changes are proposals, with a distinct question for each tool.

| Tool | Decision it should support | Proposed extension | What would establish usefulness |
|---|---|---|---|
| Bounded context reader | How much source is worth reading now? | Choose a definition, its relevant dependencies or a joint interface view; expose omissions and continuations. | Better repair success at a fixed episode budget, or lower total cost without a meaningful correctness loss. |
| Repository map | Where should investigation begin? | Return several candidate locations, evidence for each and a cheap way to distinguish them. Update ranking after observations. | Lower localization cost and fewer wrong branches, including when the initial guess is wrong. |
| Impact tracer | Which obligations might an edit break? | Prioritize contracts and callers using change type and evidence of reachability; label unresolved edges. | Fewer missed regressions per inspection budget. Graph reachability alone is not a probability of failure. |
| Test finder | Which available test would most help distinguish explanations or check a change? | Separate diagnostic tests from regression coverage; rank candidate tests by expected discrimination, execution cost and reliability. | Useful failures or defect detection sooner, while retaining final trusted regression checks. |
| Change batch planner | Which edits benefit from shared context and coordinated verification? | Estimate shared evidence, complementary contracts, extra irrelevant context and coupling risk. | Lower complete-job cost with preserved success, compared with serial work and simple fixed batches. |

Test execution would be an additional capability: the current test finder only
suggests candidates. Likewise, inferred contracts need source references and
uncertainty labels; they are not verified specifications. Start with exact
source excerpts before adding generated summaries whose own inference cost and
failure modes need measurement.

**The first controller can be small.** I would begin with the context reader.
After the agent identifies an entry symbol, enumerate a bounded set of useful
views: the symbol alone, direct dependencies, a few interface bundles and a
broader fallback. Preserve explicitly requested source. Use observable features
such as call relationships, unresolved branches, task terms and already-read
definitions to estimate which support will be useful next.

The controller can compare the cost of including support now against expected
follow-up reads. With a deliberately simplified two-view model, let b be the
extra cost of including support immediately, p the chance of needing it later,
and h the additional round-trip cost of fetching it separately. If its later
payload still costs b, batch when:

```text
b < p * (b + h), or equivalently p > b / (b + h).
```

For an illustrative b=200 and h=800 in the same synthetic cost units, the
threshold is p>0.2. This is an elementary break-even calculation, not a measured
probability or current product price. It assumes equal task quality, no extra
interpretation burden from the batch, no caching difference, and no additional
information obtained from the timing of the second read. A realistic controller
must check those assumptions and account for complementary snippets jointly.

This produces falsifiable predictions. Higher round-trip costs should favor
batching. Cheap reads and highly selective branches should favor staged access.
Tasks with coupled contracts should sometimes benefit from a joint view. Small
local changes may already be well served by the default reader. We should
preserve the cases where the extra controller cannot pay for itself.

**Connect this back to delayed dependencies and memory.** A coding agent may
learn which branch matters only after a later test or requirement arrives.
The first tool response should then preserve useful options: unresolved branch
identities, shared contracts and exact pointers to recoverable source. It may
be wasteful to retain every body while losing the relationship that tells the
agent which body it will need.

Retrievable source and transient evidence have different costs. A current
function body can often be reread. A previous test failure, a short-lived runtime
observation or a user's earlier constraint may not be reproducible from the
current checkout. Retention should account for future need, reconstruction
cost and the consequence of a wrong decision. If source remains available, we
are studying paid retrieval and context allocation, not an irreversible memory
bound. No existing bit-level theorem automatically transfers to this workflow.

**What the current evidence supports.** The [finite comparison](CODEBASE_POLICY_FINDINGS_2026-11-06.md)
has 72 authored executable versions and a known model of the possible repairs.
At its primary byte-plus-call price, compact bundles match the exact optimum,
improve synthetic reading cost in two families and tie in the third. In the
routed family, free round trips favor reading the route and then the selected
backend. The model supplies the semantics and candidate repairs in advance;
discovering them on unfamiliar code remains part of the practical challenge.

The [native Codex pilot](../experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/README.md)
also shows why configuration labels are insufficient: the context-only arm
never used a reduced source view, and no episode invoked grouping. Differences
in episode usage therefore do not establish the proposed tool mechanism. These
results justify a more precise test, with adoption recorded explicitly.

**The next evaluation should separate three claims.** First, controlled tasks
can test whether the controller reacts correctly to changed query costs,
branch selectivity and complementary evidence. Second, fresh coding tasks can
test complete workflow usefulness. Third, optional availability can test whether
agents choose and successfully operate the interface. Forcing an initial read
may help diagnose the mechanism, but its result does not establish natural
adoption.

On fresh tasks, compare ordinary search and file reading, the current reader,
a simple fixed bundle rule, and the adaptive controller. Hold the model,
task prompts, source access and episode budgets constant. Use identical candidate
views for the fixed-bundle and adaptive arms to isolate selection; a separate
comparison can add new compound views to isolate interface design. Count all
indexing, selection, fallback reads, failed edits, tests and model work.

Freeze task selection, controller parameters, grading and analysis before the
evaluation. Use independent regression checks and preserve failures, ties and
unused-tool episodes. Examine task-level costs alongside success; comparing
only successful runs can conceal a policy that fails cheaply. Include repeated
model realizations where budget permits, and keep repository-level generalization
separate from repeated trials on the same tasks. These are design recommendations,
not a frozen launch protocol or a newly executed study.

**The most promising contribution is a tested design principle.** We could show
when task-specific views, compound observations and adaptive granularity help an
agent complete coding work under a declared budget. A controller that reliably
predicts when to batch would be useful; a simple bundle rule that matches it
would also be an informative outcome. An optimality claim should always name
the task distribution, allowed tools, agent model and cost function. General
value-of-information, information bottleneck and dependency-based retrieval
ideas are established; novelty would need a focused comparison after the
practical mechanism is demonstrated.
