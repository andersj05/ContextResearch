# Safe partial answers when more than two checks fail

This is a post-hoc mathematical deduction after the complete-vector
comparisons. The 32/32, 29/32 and 24/25 complete-receipt coverage counts
and the overflow multiplicities were already known. Keep all earlier scores.
Use the same three archived allocations, dictionaries and budgets. This last
comparison tests a new contract on the same known vectors.

Require exact recovery of every vector with at most k failures, and maximize
the minimum number of *true failing IDs* retained on any denser binary
vector. No coordinate outside a truncated list is certified. Fix k = 2 in
the replays. Return the first two failures in public dictionary order when
a list overflows. Compare the complete-or-overflow list, the usual two-ID
prefix that always treats a full list as possibly truncated, and an encoding
that distinguishes a complete list from a truncated one at the same width.
For the two archives with a pre-fix pattern bound by the previous protocol,
also include a reserved word for an exact match to that already public
pattern. Keep the November 16 replay independent of base-pattern access.

Count exact answers, true failures retained and erroneous certifications.
Compare with an explicit extra truncation bit. Prove a counting obstruction
to guaranteeing k+1 distinct failures on every overflowing vector, even
for arbitrary nonlinear encoders. Check that obstruction for every actual
dictionary. Enumerate all subsets for n from 2 through 9 and k from 2
through min(4,n), covering both ordering modes, the possible-truncation
control and explicit-flag decoding. These are partial answers to old
grades. The experiment does not measure changed repair decisions or time.
