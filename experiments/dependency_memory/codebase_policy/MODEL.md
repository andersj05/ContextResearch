# Exact model and optimality scope

Let W be the finite set of authored repository versions, p a strictly positive
declared prior, and y(w) the unique successful candidate patch. A query q returns
the adapted, serialized packet o(q,w), deterministically. Its price is
c(q,w) = h + bytes(o(q,w))/1000. The codebase does not change during inspection.
Candidate patches are terminal actions and do not generate further observations.

The actor knows the family, p, y as a function on the public hypotheses, the
observation likelihood table, permitted queries and costs. It does not know the
selected w. This known finite model is considerably stronger than a coding
agent's usual knowledge. Constructing the model and the policy is offline work,
recorded separately rather than hidden inside an alleged practical saving.

## Sufficient state and Bellman recursion

After a transcript, let B contain exactly the versions consistent with its
observations. The posterior is p(w)/p(B) on B. Previous observations need not be
stored again in the decision model because B determines every future observation
distribution, terminal loss and query price. This sufficiency relies on the
declared static, deterministic environment and the absence of a memory bound.

For finite penalty L, the cheapest terminal decision has loss

    S(B) = L * min_a P(y(W) != a | B).

For the zero-error objective, S(B)=0 if y is constant on B and is infeasible
otherwise. Query q partitions B into children B_o. The minimum expected cost is

    V(B) = min(S(B), min_q { E[c(q,W)|B]
                           + sum_o P(B_o|B) V(B_o) }).

Every packet has positive length, so even h=0 gives strictly positive query
cost. A query with only one possible observation leaves B unchanged and can be
removed from any optimal policy. Repeating a previous deterministic observation
also cannot help. Every remaining query has strictly smaller children. Induction
on |B| therefore establishes optimality of the recursion over the permitted
menu: the best choice at B is either an immediate repair or a query followed by
optimal child policies. Randomizing between actions cannot beat their minimum
expected loss. The implementation uses rational arithmetic for probabilities,
costs and loss; tie-breaking affects the chosen tree but not its value.

The verifier independently enumerates reachable posterior subsets, solves them
bottom-up, and checks the optimizer's chosen action and every alternative value.
The executable grader provides a separate check that y agrees with actual source
behavior for both candidate patches on the complete declared input domain.

## Baseline interpretation

The existing reader exposes parameters; it is not itself a decision policy.
The default-first baseline forces its ordinary entry/depth-1 request and then
allows the same optimal continuation. Its expected value is

    E[c(default,W)] + sum_o P(B_o) V(B_o).

This isolates the cost of committing to that first request. It does not measure
how Codex would choose calls. The other forced requests use the same principle.
The fixed-order control exhaustively searches all leaf permutations and optimizes
when to stop along each order. It cannot choose a different next leaf after seeing
a route. The adaptive optimum can. Both share the same posterior decoder.

## Information and decision value

For the uniform parity family, y = a XOR b with independent fair bits. Hence
H(y)=1, I(y;a)=I(y;b)=0 and I(y;a,b)=1 bit. In the atomic menu, each first query
has zero immediate repair-error reduction, although two queries identify y.
If leaf prices are c_a and c_b, the exact uniform atomic value is
min(L/2, c_a+c_b). This is a finite illustration of complementary information,
not a general result that greedy information policies fail or that larger
responses are preferable. A joint-view action changes the menu and can remove
the one-step limitation.

The routed family distinguishes uncertainty about the whole version from
uncertainty needed for one repair. Unselected backend values may remain unknown
after a correct terminal decision. The local family provides a control where the
ordinary entry view already contains the required information.

Information values are measured in Shannon bits over the declared distribution.
Response sizes are measured in UTF-8 bytes. The objective uses synthetic units.
None is a provider token, dollar, attention budget or measured model loss.

## What the optimum does not cover

The optimization ranges over the declared source-reader menu and two candidate
patches. It does not optimize all possible tool programs, arbitrary encodings,
runtime probes, open-ended patches, unknown priors, agent reasoning, index
construction or provider costs. A new tool that computes the required answer
directly would change this decision problem and its cost model. Results across
72 versions and the sensitivity grid are exhaustive constructed calculations,
not independent natural coding trials or evidence of real-agent efficacy.

This applies established Bayesian sequential decision principles. See Hay,
Russell, Tolpin and Shimony, [Selecting Computations](https://proceedings.mlr.press/r10/hay12a.html).
The [earlier recovery reference](../RECOVERY_FRONTIER.md) addresses a different
restricted retention/recovery setting. Its formulas are not imported as an
optimality claim for this codebase model.
