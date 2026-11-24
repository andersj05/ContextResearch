# How many bits let an agent locate a changed test group?

Codebase model draft 0.6, November 23, 2026. On one TOMLKit dictionary with 1,215 binary tests in ten
groups, the exact answer is **4 bits** if at most one verdict changes,
**881 bits** if arbitrary changes can occur within one group, and **1,215
bits** if any groups may change. The receiver already has the complete
reference run. The sender must commit its message before learning which
reference the receiver will use. These are worst-case, zero-error payloads
with zero rereads. The same question has a different optimum when individual
test results remain accessible. [Archive comparison](../experiments/dependency_memory/results/scope_handoff_2026-11-23/REPORT.md)

The [two-cut theorem](TWO_CUT_TEST_PARITIES_2026-11-23.md) shows what
changes when the next agent must send just one bit before the reference
arrives. It characterizes both the exact first-cut width and the cases
where even a full first-cut record cannot suffice.

## The decision and the information boundary

Let \(x,y\in\{0,1\}^n\) be two complete, immutable test runs on the same
ordered dictionary. A sender sees \(x\) and sends a fixed \(b\)-bit message.
A receiver learns \(y\) and a protected subset \(S\). Its answer is one
exact bit, indicating whether any \(i\in S\) has \(x_i\ne y_i\). In the
group results \(S\) may be any one part of a public partition. A zero-read
message that answers each possible group query can also identify the full
set of affected groups. A unit reread reveals one \(x_i\). With \(y_i\)
known this is the same as learning whether coordinate \(i\) changed.

The model prices payload bits and rereads separately. Both runs, the names
and their alignment, and trustworthy reproducibility have real acquisition
costs outside the payload. The decoder has no patch, cached transcript or
hidden source-dependent advice. Its reference can be any vector consistent
with the promised change model. A changing verdict can signal either a fix
or a regression. Selecting \(S\) is an input to the theorem. The Rich
experiment illustrates why inferring it from the original issue is a
separate problem. [Repair study](../experiments/dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md)

## 1. An arbitrary change inside one group

**Theorem 1.** Partition all tests into \(g\) nonempty groups. Allow any
number of verdict flips inside at most one group. With no rereads, a
message suffices to name the affected group on every admissible input
**if and only if that same message permits recovery of the entire vector**.
Let \(p\) and \(s\) be the two largest group sizes in bits. For \(g\ge2\)
and \(g-1\le 2^p\), the exact minimum is \(p+s\) bits. For a single
group it is \(n\). For all singleton groups it is \(\lceil\log_2(n+1)\rceil\).

**Why location can require full recovery.** Any two source vectors
different in one group must receive different messages. Use one as the
reference and ask about that group. If two sources differ in exactly two
groups, make a reference by taking one of the two groups from each source
and their common content elsewhere. Relative to that *same* reference,
the two sources changed different groups. They must again receive
different messages. Sources differing in three or more groups cannot
both be within one group of the same reference. Thus every message cell
contains sources at group distance at least three. For any reference
there is at most one possible source in that cell. Decoding that source
recovers every verdict. This covers nonlinear encoders and arbitrary
decoders, including a separate decision for each protected group.

**Lower bounds.** Hold everything outside the largest two groups fixed.
All \(2^{p+s}\) resulting sources are pairwise distinguishable by the
argument above. There is also a lower bound of
\(1+\sum_j(2^{m_j}-1)\) messages, where \(m_j\) is group \(j\)'s size.
This is the number of possible sources around one reference. When all
groups are singletons, give each coordinate a distinct nonzero binary
label and XOR the labels of failing coordinates. XOR with the corresponding
reference message locates the change. This meets the second bound. Four
singletons already require three bits although their largest two have size
two in total.

**Matching construction for unequal groups.** Use the field \(K\) with
\(2^p\) elements and an \(s\)-dimensional binary subspace \(V\subseteq K\).
Identify the largest block with \(K\). Embed each remaining block linearly
in \(V\). Give them distinct public multipliers \(a_j\in K\), possible
because \(g-1\le2^p\). Encode the largest block value \(u\) as \((u,0)\)
and each other block value \(v\) as \((a_jv,v)\). Send the sum of these
pairs in \(K\times V\). It costs exactly \(p+s\) bits. Subtracting the
receiver's own message gives zero for no change or a nonzero element of
exactly one of these subspaces. Two slopes cannot agree on a nonzero
\(v\) since \((a_j-a_k)v\ne0\). The second component, or the first for
the largest block, also gives the changed bits.

The archive implementation uses a direct sum of small fields instead of
constructing a field with thousands of binary dimensions. Split the
\(p\)-bit component into chunks, each wide enough to represent every
multiplier. In each chunk multiply by the same slope label in that
chunk's own field. The difference between two slopes is invertible on
every chunk, which gives the same disjoint-subspace proof. If the group
count exceeds the stated regime one can pad the first dimension. Such
an upper bound need not be sharp.

**Public co-change constraints.** Suppose the changes permitted in group
\(j\) form a known binary linear subspace \(U_j\) of dimension \(r_j\).
The snapshots themselves may be arbitrary. Choose \(r_j\) pivot coordinates
on which restriction is one-to-one on \(U_j\), which exists by row reduction
of a basis. Encode only these coordinates of the snapshot in the group
code. On decoding, extend the recovered difference through the inverse
restriction on \(U_j\). For the converse restrict both snapshots in each
group to \(U_j\). This realizes independent \(r_j\)-bit blocks, so every
lower bound in §1 also applies with \(r_j\) in place of \(m_j\). The two
games therefore have exactly the same minimum width, including regimes in
which we only give bounds for the unconstrained block game. Ignore groups
of rank zero. If every group can change only by a single predetermined
nonzero pattern, all effective blocks are singletons. Ten such groups
again need just four bits even when a single event flips twelve tests.
A family of arbitrary single-coordinate events within one group is generally
not a subspace. Taking its linear span allows combinations and can raise
the required width.

**Unrestricted changes.** For two distinct sources take the first as
reference and ask about a group containing any changed coordinate.
Every source now needs a distinct message. The raw \(n\)-bit bitmap
attains the minimum. If the sender already has the actual reference,
it can instead compute and send the changed group directly for
\(\lceil\log_2(g+1)\rceil\) bits under one-group drift. Moving that
reference across the handoff changes the problem.

## 2. When an agent can reread individual tests

Assume now that **at most one test verdict flips**. Permit a fixed
family \(\mathcal S\) of potentially overlapping protected subsets and
give coordinate \(i\) a positive reread cost \(w_i\). Write \(w(T)\) for
the sum of its costs. Let \(M=2^b\). Partition the **coordinates** into
\(M\) labeled bins \(C_0,\ldots,C_{M-1}\), allowing empty bins. Bin zero
also contains the possibility of no change.

**Theorem 2.** The minimum worst-case adaptive cost is the minimum over
all such partitions of the following quantity, maximized over \(S\in
\mathcal S\):

\[
\max\left\{w(C_0\cap S),\
      \max_{j>0}\min\{w(C_j\cap S),w(C_j\setminus S)\}\right\}.
\]

For \(M=1\) omit the inner maximum. To prove the converse, fix any
reference \(y\), including \(y=0\). The encoder partitions the possibilities
\(y,y\oplus e_1,\ldots,y\oplus e_n\) by their messages. Relabel the
unchanged message zero. On its no-change path every protected candidate
in this bin must be tested. In any other bin a flip is certain. Follow
the decision tree along replies reporting agreement. It must exhaust
either the protected side or its complement before both answers cease
to be possible. That path prefix is feasible for a candidate on the
other side. This proves the stated lower bound even with adaptive order.
Testing the cheaper side attains it. For achievability *uniformly over all
references*, assign each test its bin's \(b\)-bit label and XOR the labels
of failing tests. The difference of the two messages yields the bin
of the changed test for every \(y\). This is why optimization over a
single local partition suffices for arbitrary global encoders.

**Closed forms.** For all protected subsets and unit rereads, a limit of
\(q\) rereads permits at most \(q\) coordinates in the zero bin and
\(2q+1\) in each other bin. An adversary can split any nonzero bin as
evenly as possible. Conversely those capacities always suffice. Exact
reconstruction permits \(q+1\) possibilities in each bin, including the
no-change possibility in bin zero, since one candidate can be inferred
after eliminating the others. Distribute labels up to those capacities.
Thus the two optimal worst-case costs are

\[
q_{\rm decision}=\max\!\left(0,\left\lceil\frac{n+1-M}{2M-1}\right\rceil\right),
\qquad
q_{\rm full}=\left\lfloor\frac{n}{M}\right\rfloor .
\]

At 1,000 tests and five saved bits this is **16 rereads** to decide about
any later subset and **31** to reconstruct the run. Five fixed literal
verdicts require **995** on the no-change path if all remaining tests are
protected. If one nonempty protected subset is known *before* encoding,
one parity bit suffices with zero rereads. With a late choice among \(g\)
disjoint nonempty groups, one code must distinguish no change and all
\(g\) group profiles. One XOR label per group meets the lower bound of
\(\lceil\log_2(g+1)\rceil\) bits. For overlapping scopes the exact
zero-reread count is the number of distinct coordinate membership profiles
together with the all-zero profile, counting duplicates once.

## 3. What happens at the first violation of the promise?

Suppose every coordinate belongs to a protected scope. Require an answer
on zero or one flip and an explicit “too many” flag on exactly two, with
no rereads. The exact width is \(1+\lceil\log_2 n\rceil\). Sources one
or two flips apart are incompatible by taking a source as reference.
At distance three select a reference one flip from the first and two
from the second. It requires an ordinary answer in one case and the flag
in the other. The union of the radius-one balls about \(0\) and \(e_1\)
therefore contains \(2n\) mutually incompatible sources. For achievability,
send global parity and the XOR of distinct zero-based coordinate indices.
An odd parity difference identifies the changed index. An even nonzero
index difference flags two flips. Within the promise only the all-zero
difference can mean no change. This is the classical extended Hamming
syndrome with a clean transmitted message. If a correct answer on two
flips is also acceptable, flagging every double is a stronger contract.
The radius-one clique still gives a lower bound of
\(\lceil\log_2(n+1)\rceil\) bits in that relaxed setting.

**Allowing error changes the engineering choice.** With ten groups and at
most one arbitrarily changed group, first fingerprint each block longer
than 20 bits with an independent publicly chosen binary linear map to
20 bits. Retain shorter blocks exactly. Apply the construction of §1
to these shorter blocks. At most **40 bits** suffice. For any fixed unequal
pair within one group, independent uniform rows make the probability of
an all-zero fingerprint difference at most \(2^{-20}\). Otherwise the
group is recovered exactly. A collision reports no change. This is a
per-comparison bound for inputs fixed independently of the random maps.
Shared randomness and initialization must be supplied and priced. A
different control stores one 20-bit fingerprint per group. It costs 200
bits for ten groups and answers any one fixed group query with the same
error bound even if several other groups changed. For a guarantee on all
queried groups together, account for all comparisons. These are theoretical
alternatives, with no measured latency saving.

## Precedents, checks and open question

Error-locating codes already ask which sub-block contains an error.
Dass and Madan, for example, study low-density burst patterns. Our
equivalence to full correction in §1 depends on allowing every nonzero
pattern in the group. [Their definitions](https://www.kurims.kyoto-u.ac.jp/EMIS/journals/AUA/acta33/Paper14-Acta33-13.pdf).

Hamming supplied single-error correction and double-error detection.
Mixed-alphabet codes already use disjoint subspaces to correct a single
symbol error. Function-correcting codes explicitly distinguish protection
of a function from full reconstruction. Systematic data structures
study stored index bits versus later probes, and universal hashing gives
the randomized comparison above. The deductions here specify the late
reference, permitted requests and read interface for test runs. External
priority review of the sharp formulas is open. [Hamming](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf),
[mixed codes, §2.1](https://hrcak.srce.hr/en/file/207090), [function-correcting codes](https://yaakobi.net.technion.ac.il/files/2024/02/80_FCC_IT23.pdf),
[systematic bit probes](https://www.brics.dk/RS/03/44/index.html) and [universal hashing](https://research.ibm.com/publications/universal-classes-of-hash-functions--1).

An independent solver enumerated 35,701 encoder partitions over six
finite games, minimizing over adaptive trees on actual source vectors.
Four weighted scope families supplied separate checks. Seven complete
small block games checked the location and reconstruction obstructions,
including unequal blocks and a singleton counterexample to an
unconditional two-largest rule. [Reproduce the calculations](../experiments/dependency_memory/scope_handoff/README.md).

The ordinary lossless failure list is an important control. With a mode
bit, a gamma-coded count and fixed-width IDs it used two or 140 bits on
the four actual TOMLKit runs, below the 178-bit family-constrained width.
A fixed worst-case guarantee and the observed length of a variable-size
archive answer different operational questions.

The next useful unknown is the family of changes a real test runner can
justify **before** it discards a run. As a first check we grouped parameter
cases by their recorded names, sent one representative per family and
counted every violation. A later study can derive groups from the actual
assertions or shared fixtures before testing new revisions. It should price
the full bitmap, ordinary hashes, and targeted reruns alongside any saving.
[Parameter-family results](../experiments/dependency_memory/results/scope_handoff_2026-11-23/REPORT.md)
