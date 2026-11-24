# Reproduction and validation

A clean export of commit `3ebe3e1f` contained 949 Git blobs
(186,374,645 bytes). These included the case and grade records, the
original pathspec source and all three candidate production patches.
An isolated Python process rebuilt the study from that export. It matched
the saved outputs on 1,098 child games, 1,046 scope families, 56 candidate
grades and all six progressive-log cohorts.

From that same export we separately repeated the five code versions with
and without the two pinned Windows CPython 3.12 wheels. All ten event
streams matched the stored configurations, class comparisons and outcomes.
The public recorder also passed a command-line fixture exercising nested
labels, a mutable parameter, checkout-relative reads, skips, printed
test output and a genuine assertion failure.

Repository-wide unittest discovery used the project root as its top-level
directory. It covered 1,550 distinct test IDs. The initial pass gave
1,495 passes and 43 skips. Eight dashboard tests passed when rechecked
with loopback access, and four historical wrapper tests passed with
their test interpreter pointed at the available project pytest/Hypothesis
environment. Reconciliation by ID gave **1,507 passed and 43 skipped**.

The full scientific validator passed all **300 check categories** with
zero errors, including the parent and child games, archived candidates,
progressive-log cohorts and recovered pathspec comparisons.

The manuscript built with 78 cited sources. A committed navigation audit
resolved 4,999 links across 787 documents and checked 103 claims and
120 catalog entries before adding this verification page. The generated
experiment and agent-tool views matched their catalogs. The PDF was rendered
and inspected. Its text layer contained eight original-code cells and 32
repair cells, and its two source links were present.

[Study report](REPORT.md) ·
[Runtime contracts and commands](../../scope_handoff/README.md)
