# The price of forgetting before the reference arrives

On a suite of 1,000 binary tests with at most one changed verdict, **10
bits** suffice to decide whether any later protected subset changed if
the reference arrives before the final compression. Move the same
reference just past a mandatory **one-bit** handoff, and the first agent
must retain **all 1,000 bits**. Both workflows end in a one-bit decision.
They see the same source, reference and query. Only the order of the
reference and the final cut differs.

## The game

The sender sees a complete run \(x\), sends a fixed-width parent message,
and loses \(x\). The updater sees the parent and the protected set \(S\).
It sends exactly one bit and loses the parent. The receiver knows \(S\),
the bit and a complete reference run \(y\). It must report whether \(x\)
and \(y\) disagree anywhere in \(S\). All three parties know the dictionary
and the family of possible scopes. Values and references have no
distribution. There are no rereads, earlier transcripts, or paid recovery.
The reference may be any run satisfying the change promise. Parity and
rank below use the binary field. [Fixed contract](../experiments/dependency_memory/scope_handoff/TWO_CUTS.md)

## A sharp result for one flipped verdict

**Theorem.** Let \(A\) be the incidence matrix of scopes against tests,
let \(r\) be its binary rank, and let \(d\) count its *distinct columns
and the zero column*, counting duplicates once. If \(x\) and \(y\) can
differ on at most one test, the minimum first-cut width is

| When the complete reference becomes available | Exact first-cut bits |
|---|---:|
| After the updater sends its one bit | \(r\) |
| At the updater before it sends its one bit | \(\lceil\log_2 d\rceil\) |

**Late reference.** Fix a nonempty scope \(S\). Compose the parent and
updater to obtain a Boolean function \(h_S(x)\). When \(x=y\), the
receiver must answer “unchanged” on \(h_S(y)\). A protected one-test flip
is possible at *every* reference, so the other bit must mean “changed”
there. It follows that flipping a protected coordinate must toggle
\(h_S\); flipping any other coordinate must preserve it. Traversing the
cube from zero gives
\[
h_S(x)=h_S(0)\oplus\bigoplus_{i\in S} x_i.
\]
Thus the child bit is forced to be the protected parity, up to complement.
The parent must determine every requested parity. As \(x\) ranges over
the cube, \(Ax\) takes exactly \(2^r\) values. A basis of \(r\) parities
attains the bound. When decoded, the sender's protected parity differs
from the reference parity exactly when a protected test flipped. Every
minimal-state parent is a relabeling of the basis information. An empty
scope always has the same answer and adds no rank.

**Earlier reference.** A fixed reference permits all distinct columns of
\(A\) as answer profiles of single changes, plus the zero profile. Those
\(d\) possibilities require distinct messages. Assign a distinct nonzero
binary label to each nonzero profile and zero to the zero profile. The
sender XORs the labels of failing tests. At the middle cut the updater
XORs that message with the corresponding reference message, reads the
scope's entry in the resulting profile, and sends the final answer.
This construction also works when the parent survives until the receiver
has the scope and reference. Both timings charge the same final bit.

For \(g\) nonempty disjoint test groups the costs are \(g\) bits versus
\(\lceil\log_2(g+1)\rceil\). For all possible subsets (or all singleton
requests) they are \(n\) versus \(\lceil\log_2(n+1)\rceil\).
The 1,215-test TOMLKit dictionary has ten recorded groups, hence **10 vs
4** first-cut bits for the group queries. For its two Markdown dictionaries
the collector-based scopes were singletons, giving **1,053 vs 11** and
**1,076 vs 11**. These numbers follow from the public dictionaries. We
did not run agents through those bit limits. There can also be zero timing
penalty. On three tests with the three two-test pairs as scopes, the third
incidence row is the XOR of the first two. The rank is two, the distinct
profiles including no change number four, and both timings require two bits.

## Which decisions can survive one bit?

Let the allowed differences form any public set \(D\) containing zero,
independent of the reference. The desired binary answers for all future
queries form a profile \(a(d)\), with \(a(0)=0\). For protected subsets
the entry for \(S\) is whether \(\operatorname{supp}(d)\) meets \(S\).
The individual tests need not change independently.

**General criterion.** A one-bit child before the reference is feasible
if and only if every XOR relation among allowed changes is respected by
their answer profiles:
\[
d_1\oplus\cdots\oplus d_k=0
\quad\Longrightarrow\quad
a(d_1)\oplus\cdots\oplus a(d_k)=0.
\]
When feasible the minimum parent width is the rank of
\(\{a(d):d\in D\}\). When infeasible, increasing the parent width to
the entire original run still cannot produce a sufficient one-bit child.

**Proof.** For any nonconstant individual decision the unchanged world at
reference \(y\) uses one bit value, and at least one admitted change at the
same \(y\) requires the other. Therefore
\(h_S(y\oplus d)=h_S(y)\oplus a_S(d)\) for every \(y,d\). Following a
closed walk of allowed changes proves the displayed necessity. A constant
decision contributes a zero row. Conversely the relation criterion makes
\(d\mapsto a(d)\) a well-defined linear map \(L\) on the span \(U\) of
the allowed differences. Extend it to the full cube by assigning zero
on a fixed complementary subspace. The sender stores the coordinates
of \(L(x)\) in a basis of its image. The updater sends its requested
component; the receiver combines it with the same component of \(L(y)\).
For a lower bound restrict inputs to \(U\). On this subspace all the
nonconstant child functions are forced up to their individual constant
offsets, so the parent must distinguish all \(2^{\operatorname{rank}L}\)
profiles. Behavior in other cosets cannot evade this bound.

**The smallest obstruction has two tests.** Protect both and allow either
to change alone or both to change together. Each of these three events
should say “changed”. Yet the first two differences XOR to the third
while their two “changed” answers XOR to “unchanged”. The one-bit child
is impossible even with an unlimited parent. With two final bits the
updater can send both test results. With the reference before the cut it
can instead make the comparison directly. This locates the obstruction
at the second cut.

## Evidence and scope

The finite solver enumerated every Boolean child, every partition of the
full source cube into parent messages, and every scope family through
three tests. The 138 families agreed with the rank formula. A separate
enumeration checked 2,217 possible partial binary decision problems,
including all 1,328 impossible instances. Finite checks are independent
of the proof and are restricted to these sizes. [Program](../experiments/dependency_memory/scope_handoff/timing.py)
and [computed results](../experiments/dependency_memory/results/scope_handoff_2026-11-23/timing-evidence.json).

Zero-error random access gives the familiar lower bound for singleton
queries, and information-theoretic caching already treats sequential
coding for a later function. The additional deductions here are the
forced parity of a one-bit child, the finite rank characterization on
allowed changes and the matched reference-timing comparison. They use
elementary linear algebra. Priority for this formulation and performance
under realistic token budgets remain open. [Random access](https://arxiv.org/abs/quant-ph/9904093)
and [sequential coding for computing](https://arxiv.org/abs/1504.00553v2).

The one-bit cut makes an exact solution possible and isolates a failure
mode. Characterizing the first-cut width for a two-bit child, where an
updater can distinguish more than two classes at each reference, is an
open extension of this result.
