# How much of a test run can a short handoff preserve?

November 18, 2026. Mathematical follow-up to [codebase draft 0.5](CODEBASE_MODEL.md).

An exact command log tells a receiver where to look. A tighter question is
what to keep when the entire test result will not fit. **Two ID fields can
report every verdict on runs with up to two failures and still identify two
true failures on every larger run.** Field order carries the completeness
signal. At the sizes of all 24 issue dictionaries studied here, no encoder
with the same bit budget can guarantee a third failing ID while retaining
the sparse-run guarantee. The minimum width for the two-failure guarantee
costs at most one bit more than the best code that discards everything on
overflow. Nine of the 24 dictionaries require zero extra bits. Sections 4
and 5 give the proofs and the exact price of a third guarantee. [C90, C92]

The distinction mattered in archived grades. A one-bit answer covered 96.17%
of eligible test queries in one cohort, including zero of its nine failures.
A complete-or-overflow list with room for two IDs captured 9/9 failures there
and 1/37 on four different upstreams. The partial list captured 7/37 on the
latter and 4/5 in a third cohort. A plain first-two prefix retained the
same failing IDs, but sometimes left the completeness of the list ambiguous.
The dictionary and identity of the immutable run were shared. [C89, C91]
[Initial replay](../experiments/dependency_memory/results/paired_receipts_2026-11-18/REPORT.md)
and [transfer with stronger controls](../experiments/dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md).

## 1. What to keep when another observation may arrive

Suppose there are \(m\) publicly named, disjoint pairs of check results.
Each result is independently uniform on a shared alphabet of \(q\ge2\)
values. At the first cut an encoder sees every value and keeps any message
\(M\) with at most \(q^b\) states, for an integer \(b\ge0\). A cue then names
one pair. An updater sees only \(M\) and that cue and sends a single \(q\)-ary
symbol \(Y\). Only after this second cut does the receiver learn the target
endpoint, and whether its companion has been supplied exactly. The two
endpoints refer to the same immutable run. Pair, target and disclosure
are drawn independently of the values. Their joint law is public.

For a particular pair \(A,B\), let \(r_A,r_B\) be the unconditional request
probabilities for its two endpoints, including selection of the pair. A
request for \(A\) comes with \(B\) at no extra cost with probability \(p_A\),
and conversely with probability \(p_B\). A fresh exact read of either endpoint
is available at its positive fixed price \(c_A,c_B\). The receiver may buy
the cheaper companion first and decide what to do next. It must answer
correctly on every source input. Its objective is expected incremental
read cost. Variable message length, addresses, archives and prior sessions
cannot convey additional information. All codebooks, prices and the choice
of pairs to retain are public before seeing the source.

**Theorem 1.** The greatest saving from direct target reads equals the sum
of the largest \(\min(b,m)\) pair values. For each pair its value is the
largest of the following three numbers. [C87]

| Symbol retained for that pair | Expected saving |
|---|---|
| The value of \(A\) | \(r_Ac_A\) |
| The value of \(B\) | \(r_Bc_B\) |
| The reversible difference \(A-B\bmod q\) | \(r_A[p_Ac_A+(1-p_A)(c_A-c_B)_+]+r_B[p_Bc_B+(1-p_B)(c_B-c_A)_+]\) |

Here \((x)_+=\max(x,0)\). On a difference receipt, a supplied companion
recovers the target immediately. If the companion is absent the receiver
buys whichever endpoint is cheaper. Even an arbitrary nonlinear joint
encoder and an adaptive zero-error receiver cannot improve the stated value.

**Proof.** Measure entropy and mutual information in base \(q\). Fix a pair
and its child symbol \(Y\). Put
\[
a=I(A;Y),\quad d=I(B;Y),\quad z=I(A;B\mid Y).
\]
Independence gives \(s=a+d+z=I(A,B;Y)\le1\). All three terms are
nonnegative. For an \(A\) request with a free \(B\), any remaining ambiguity
requires a paid \(A\) read. A \(q\)-valued unknown has entropy at most
one, so the expected cost is at least \(c_AH(A\mid B,Y)\). Its saving is
therefore at most \(c_A(a+z)\).

Without the companion, condition on \(Y=y\), and write \(h=H(A\mid y)\)
and \(h'=H(A\mid B,y)\). Then \(0\le h'\le h\le1\). Every strategy costs at
least
\[
c_Ah' + \min(c_A,c_B)(h-h').
\]
A free exact answer requires \(h=0\). Reading \(A\) directly costs \(c_A\),
which bounds the display from above. If the receiver first buys \(B\), it
pays at least \(c_B+c_Ah'\), again at least the displayed quantity. Repeated
reads return the same values. Averaging over \(Y\) gives an upper bound
\(c_Aa+(c_A-c_B)_+z\) on the saving. The argument for \(B\) is symmetric.
Thus the joint saving on this pair is bounded by \(a\) times the first entry
of the table, \(d\) times the second, and \(z\) times the third, added together.
It is at most \(s\) times the largest entry.

Write \(U_i=(A_i,B_i)\). Each possible \(Y_i\) is produced from the same
parent and its public cue. Data processing, independence of the pairs, and
conditional entropy subadditivity give
\[
\sum_i I(U_i;Y_i)\le\sum_i I(U_i;M)
 \le I(U_1,\ldots,U_m;M)\le H(M)\le b .
\]
Consequently \(0\le s_i\le1\) and \(\sum_i s_i\le b\). Allocating unit
weight to the largest pair values maximizes this linear upper bound.
Storing the indicated literal or difference for exactly those pairs attains
it. For an unselected pair the updater sends a fixed symbol in the same
alphabet. Randomness independent of the inputs can be made public for the
converse and conditioned upon, so it cannot improve the optimum. \(\square\)

At equal read prices, equally likely endpoints and common availability \(p\),
a literal answers half of requests without another read. The difference
answers fraction \(p\). It wins strictly above \(1/2\). With 4:1 demand and
equal prices the threshold is \(4/5\). Unequal prices use the table, including
the cost of deliberately acquiring a missing companion.

The intermediate cue can now make the first cut matter. For two equally
likely pairs, one parent bit, one child bit and a guaranteed free companion,
the minimum is **one half of a paid read**. An encoder that keeps the full
prefix until it learns the pair reaches zero paid reads with the same final
bit and exactly the same free companion. Theorem 1 rules out any joint
encoding that closes this gap. In the earlier 72-decision study every final
notebook could instead be reproduced by a single cut.

## 2. What one bit can certify when checks usually pass

Assume the input is now a binary vector of \(n\) results. All \(2^n\) inputs
are admissible for correctness. An arbitrary law \(P\) scores performance,
even if some inputs have zero measured frequency. After one bit has been
sent, a named coordinate must be answered exactly or reread. Query weights
\(w_i\ge0\) may include a direct reread price and are independent of the
current input. There is no extra observation in this theorem.

**Theorem 2.** An optimal one-bit message either stores one named coordinate
or reports whether a fixed set \(S\) agrees with a fixed binary pattern
\(v\). The greatest expected weight certified without a reread is [C88]
\[
\max\left\{\max_i w_i,\quad
   \max_{S\ne\varnothing,\,v} P[X_S=v]\sum_{i\in S} w_i\right\}.
\]

**Proof.** A coordinate can be certified by a message label only when it is
constant throughout that label's preimage. Suppose label 0 fixes coordinate
\(i\) and label 1 fixes a different coordinate \(j\). A vector with both
opposite values would belong to neither preimage, an impossibility. If both
labels fix anything, they must therefore fix the same single coordinate
to opposite values, which is a literal. If just one label fixes coordinates,
its preimage lies in the set \(X_S=v\) for the coordinates it fixes.
Replacing that label's preimage by the whole matching set can only increase
the weight certified on that label. This partition is implementable with
one bit. A singleton group is covered by the literal case. Empty message
cells offer no benefit. \(\square\)

The empirical optimization also has an exact shortcut. Given \(t\) training
vectors, enumerate their nonempty subsets. For each subset, take every
positive-weight coordinate on which its rows agree. Extending a candidate
this way retains all its matching training rows and can only increase its
weight. Every positive-mass optimal pattern has such a matching subset.
Comparing these patterns and the best literal finds the training optimum
in at most \(2^t-1\) subsets, regardless of the number of tests. The search
is exponential in training rows. Its optimizer uses no evaluation rows.

For two independent, identically biased binary outcomes, the single-symbol
calculation also covers intermittent disclosure. Let \(t\in[1/2,1)\) be
the majority-outcome probability and \(p\) the probability of a free
companion for either target. With equal prices and equal target demand the
exact probability of avoiding a paid read is
\[
\max\{1/2,\ p,\ (1-p)t^2+pt\}.
\]
The sixteen Boolean functions consist of two constants, four literals, two
parity functions, and eight indicators of single states or their complements.
The best single state has both majority values. It certifies both target
directions with probability \(t^2\) without a companion. With a companion
it resolves the target precisely when the companion takes its specified
value, with probability \(t\). For example, at \(t=7/8,p=0\) this bit resolves
\(49/64\), compared with \(1/2\) for a literal. Real pass/fail data can be
both biased and dependent, which is why the uniform half-threshold alone
cannot select an engineering policy.

## 3. How many bits preserve every rare failure?

Suppose every vector with at most \(k\) failing tests must be recoverable in
full. Any other vector can force a safe abstention. Let
\[
K=\sum_{j=0}^{\min(k,n)} {n\choose j}.
\]
The minimum fixed payload width is
\(\lceil\log_2(K+\mathbf1_{k<n})\rceil\) bits. Each of the \(K\) sparse
vectors needs a distinct message, since a differing coordinate could be
requested. If a dense vector exists it cannot share a sparse message without
making a sparse answer ambiguous. For achievability rank the failure sets
by size and then within size, reserving one additional symbol for overflow.
The decoder reconstructs the entire vector or abstains. This counting result
specifies worst-case coverage of the declared sparse family. A shorter
encoding can suffice for a particular sample. [C88]

Ordinary sorted failure IDs give a strong implementation baseline. At two
exceptions the rank saved one or two bits relative to the plain fixed-width list
on each of the eight issue dictionaries. Both recovered the same nine
failures in round two. The one-bit broad policy had resolved none of them.
An experiment that scores only mean lookup coverage can therefore favor the
wrong receipt for someone investigating a failure. [C89]

## 4. What survives when the failure list overflows?

Give the tests public IDs \(1,\ldots,n\), reserve zero for padding and take
\(2\le k\le n\). Each of the \(k\) fields has \(d=\lceil\log_2(n+1)\rceil\)
bits. Correctness must hold for all binary vectors for the same run. A
failure report names distinct IDs whose true verdict is failure. A complete
report additionally certifies that every unlisted test passed.

**Theorem 3.** At \(B=kd\) bits there is a code that completely answers every
vector with at most \(k\) failures and certifies at least \(k\) failures on
every denser vector. If \(n\ge k+1\) and
\[
   \sum_{j=0}^{k+1}{n\choose j}>2^B ,
\]
then \(k\) is the greatest achievable worst-case number of failures on those
denser vectors under the complete-sparse guarantee. [C90]

**Construction.** Send up to \(k\) failures in ascending ID order with
trailing zero padding. When there are more than \(k\), take the first \(k\)
and send them in strictly descending order. Only a full list can descend.
For example, the two fields \((3,8)\) certify that exactly tests 3 and 8
failed. The word \((8,3)\) certifies both failures and that at least one
later test failed. A decoder can always return the listed failures and
abstain on additional requests. Since the first-\(k\) rule is public, it
can also certify the skipped IDs before the last selected failure as passing.

**Converse.** Each vector of weight at most \(k\) needs a private message,
because it must be entirely recoverable. Now consider every source vector
with exactly \(k+1\) failures. To identify \(k+1\) distinct true failures
the decoder must name that vector's precise failure set. A message for it
can be shared with neither another such set nor a distinct sparse vector.
Counting these disjoint message requirements gives the displayed bound.
The argument applies to arbitrary encoders and any fixed public dictionary
and auxiliary pattern, even with independent shared randomness and universal
zero-error guarantees. At \(n=1{,}000\), two 10-bit fields give 1,048,576
messages. Guaranteeing a third failing ID would require at least 166,667,501.
A larger run can sometimes reveal more than \(k\) failures. The bound is
on the minimum over all dense runs. \(\square\)

A conventional prefix with unknown completeness also retains \(k\) true
failures on overflow. When exactly \(k\) fail, that prefix can leave later
IDs ambiguous. An explicit truncation bit yields exactly the order code's
answers at one more bit. To obtain **all** coordinate implications in any
of these codes, suppose the last selected ID is \(m\). Every earlier
unlisted ID passed. With unknown completeness every subset of the remaining
IDs can occur. With known truncation only nonempty subsets can occur, so
exactly one remaining ID would force one additional failing verdict.
Intersecting all source vectors for each message confirmed this decoder on
4,188 small message preimages. [C91]

**Alternative use of the same fields.** With two fields and a fixed public
pre-fix mask, a different code can fully recover every vector with at most
two changes from either all-pass or that mask. Use ascending pairs and
singletons followed by zero for the all-pass reference. Use descending
pairs and singletons preceded by zero for changes from the pre-fix mask.
The reserved words \((0,0),(1,1),(2,2)\) represent all-pass, the exact
pre-fix mask and overflow. Give all-pass-relative encodings precedence where
the two neighborhoods overlap. This uses at most
\(2[1+n+\binom n2]+1=n^2+n+3\le(n+1)^2\) words for \(n\ge2\).
The two-neighborhood code uses descending words for complete differences.
The partial-list code uses descending words for failing IDs and can also
reserve a repeated word for a single exact pre-fix match. Each decoder
requires its specified public interpretation and, where used, the measured
pre-fix mask. [C90]

## 5. The exact price of keeping real failures on overflow

Let \(n\ge k+1\), \(K=\sum_{j=0}^k\binom nj\), and require \(r\) named
true failures on *every* denser run, where \(1\le r\le k+1\). The message
can use any representation. In particular, the encoder may choose useful
IDs other than the first failures in dictionary order.

**Theorem 4.** The minimum number of distinct messages is
\(K+T(n,k+1,r)\), where \(T(n,s,r)\) is the minimum number of \(r\)-subsets
such that each \(s\)-subset contains at least one. This is the classical
Turán-system parameter. At the boundary \(r=s\) it equals \(\binom ns\).
The minimum width is the ceiling of the base-two logarithm of the message
count. [C92]

**Proof.** The sparse vectors consume \(K\) messages that no dense source
can use. From every message used on dense sources select any \(r\) failures
the decoder guarantees. Those IDs must occur in all sources producing that
message. Applied to every source with exactly \(k+1\) failures, the selected
sets form a Turán system. Conversely, publish a smallest such family and
its order. Every dense failure set contains a \((k+1)\)-set, hence a family
member. Sending its index certifies its \(r\) failure IDs. Separate labels
for the \(K\) sparse sources complete the code. \(\square\)

**Exact costs at \(k=2\).** With \(K=1+n+\binom n2\), the possible
guarantees have the following sharp costs. The case of a single guaranteed
ID uses a set of \(n-2\) named tests. Its complement can contain no triple.

| Failures guaranteed when at least three fail | Minimum messages | At 1,000 tests | Minimum bits |
|---:|---|---:|---:|
| 0 | \(K+1\) | 500,502 | 19 |
| 1 | \(K+n-2\) | 501,499 | 19 |
| 2 | \(1+n^2-\lfloor n^2/4\rfloor\) | 750,001 | 20 |
| 3 | \(K+\binom n3\) | 166,667,501 | 28 |

For two guarantees, take any family of pairs covering every triple. The
graph formed by the pairs *outside* the family contains no triangle.
Mantel's theorem bounds its edges by \(\lfloor n^2/4\rfloor\). To see the
bound, let \(e\) be its number of edges. For an adjacent pair \(u,v\),
\(d(u)+d(v)\le n\) because the endpoints have no common neighbor. Summing
over edges and applying Cauchy–Schwarz gives
\(4e^2\le n\sum_v d(v)^2\le n^2e\). A complete bipartite graph with parts
as nearly equal as possible attains the bound. Thus the optimal family
consists of all pairs *within* a part. Any three failures include two in
the same part. A public split at the midpoint of the dictionary and a
standard pair rank implement this optimum without transmitting a codebook.
[Definition of a Turán system](https://arxiv.org/html/2501.15457v2) and
[Mantel's theorem, §2.1](https://yufeizhao.com/gtac/fa17/gtac17.pdf).

The one-bit upper bound itself has a simple implementation for every \(k\).
Rank the first \(\min(k,|F|)\) failures of the true failure set \(F\) and
add one truncation flag. There are only \(K\) ranks. Equivalently
\(T(n,k+1,k)\le\binom nk<K\). Thus the extra minimum fixed-width cost over
complete-or-overflow is always **zero or one bit**. For \(k=2\) it was
zero on nine and one on fifteen of the 24 archived issue dictionaries.
Compared with two ordinary ID fields the optimum saved two bits on eight
dictionaries, one on eleven and zero on five. These are costs of a
worst-case guarantee, independent of how often any particular test fails.
The balanced split can return different two IDs from the prefix decoder.
The prefix's empirical lookup totals describe the prefix only. Enumerating
33,864 possible pair families for three through six tests and round-tripping
all 2,040 vectors for three through ten tests verified the construction.
[Machine-checked costs](../experiments/dependency_memory/results/paired_receipts_2026-11-18/witness-capacity.json)

Prescribing the specific *first* \(k\) IDs gives another strong control.
Its exact message count is \(K+\binom{n-1}{k}\). Every \(k\)-subset of
the first \(n-1\) IDs occurs as a different required dense prefix by adding
ID \(n\), and no other dense prefix is possible. A rank for each such
prefix attains the count. At \(n=1{,}000,k=2\) this requires 999,002
messages and also fits in 20 bits. Across the same 24 dictionary sizes
the optimum for any two failures matched this optimal first-two code in
16, and saved one bit in eight. The simple sparse rank with an explicit
flag matched the any-pair optimum in fifteen. This isolates the possible
payload value of choosing which failures to return. The original
first-two completeness and lookup guarantees can be retained wherever
the two sharp widths tie. [C92]

## Scope and prior work

The arithmetic for reversible differences is complementary delivery, and
paid side information has an established information-theoretic literature.
The all-pass observation is the classical group-testing implication.
Ranking a fixed-weight binary vector is classical enumerative source coding.
The priced converse, delayed-pair allocation, full-cube characterization
of one-bit certification and the finite partial-list guarantee are the
deductions proved here.
The scope includes fixed, shared dictionaries, exact old results and a
specific menu of paid reads. Correlated side-channel availability,
cross-pair paid queries, unverified source changes, task discovery and
the effect on final repairs require different evidence. This is a local
proof and bounded source comparison. External review and priority are open.
[Focused readings](../sources/READING_GUIDE.md)
