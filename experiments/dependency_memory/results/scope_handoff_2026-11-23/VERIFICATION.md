# Independent checks of draft 0.6

An export from Git objects at commit 9b3b7ae8 reproduced both tracked
result files. It contained 836 files, including the two older grade exports,
the named qualification grades, the coding and verification programs, and
the two-page brief. The verifier ran in an isolated Python process from
that export. It had no original study runtime, upstream checkout or model
service. An independent check of the same Git revision resolved 4,938
internal links across 780 documents, 100 paper claims, and 118 catalog
entries. The committed catalog views matched their source.

The full repository validator passed all 295 check categories with zero
errors, including the two-cut result across 138 protected-set families.

The first exact solver checked 35,701 encoder partitions across six
unweighted games and separately checked four weighted families. The second
solver enumerated all 138 protected-set families through three tests and
all 2,217 partial binary decision games through that size. The block
decoder matched 2,508 admissible source/reference pairs across seven
complete small games. The archived checks covered 132 initial and 48
additional candidate pairs. Both the plain variable-length log and the
finite-field code were decoded on actual archived vectors.

The repository test collection comprised 1,543 distinct tests. The complete
module allocation preceded the final two new tests, which passed in the
eight-test study module. Eight local dashboard tests passed on a loopback
recheck. Four older wrapper tests passed after pointing them to the
project's available Python 3.12 pytest and Hypothesis packages. The
default archived wrapper interpreters had incomplete installations.
Reconciliation against the final collection gave 1,500 passed and 43
skipped. The manuscript built with 75 cited sources. Both PDF pages were
rendered, inspected and checked for their reported numbers and source links.

[Proof and finite games](../../../../research/TWO_CUT_TEST_PARITIES_2026-11-23.md) ·
[Archive and ordinary-log comparison](REPORT.md) ·
[Reproduction commands](../../scope_handoff/README.md)
