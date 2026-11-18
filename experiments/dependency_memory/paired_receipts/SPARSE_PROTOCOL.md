# Follow-up on preserving failures

The initial one-bit replay resolved 22,789 of 23,696 broad queries and none
of nine failing queries. Its broad rule resolved none of 28 queries selected
by earlier failures. Those aggregates motivated this follow-up. It reuses
the same 32 round-two patches and supplies no independent confirmation.

Before evaluating the sparse formats, fix four capacities in numbers of
exceptions, k = 0, 1, 2 and 3. For n public, binary, completed tests, encode
the complete set of failing indices when its size is at most k. For every
other input send an explicitly budgeted overflow symbol and answer no
coordinate from that symbol. Give a counting converse for coverage of every
such sparse vector, including safe operation outside that family.

Compare the minimum fixed-width format with a plain list of up to k failing
indices and the full n-bit bitmap. Both sparse formats get the same public
dictionary, handle overflow and must reproduce the same exact answers. For
k = 1 the plain field encodes empty, one index, or overflow. For k >= 2 use
k fixed-width index-or-padding fields and reserve the illegal repetition
of index one for overflow. At k = 0 the ordinary all-pass flag is enough.
Report the bit ranges across issues, equal-patch and case-weighted coverage,
covered vectors, failing cases and overflow identities for all capacities.
The cap is on each patch payload. Dictionary storage, version and integrity
bindings, and the cost of obtaining the original grade stay separate.

Run a round trip on every round-two vector for both formats and enumerate
every binary vector up to length eight for all four capacities. No model
calls, new patch attempts or timing claims enter this comparison.
