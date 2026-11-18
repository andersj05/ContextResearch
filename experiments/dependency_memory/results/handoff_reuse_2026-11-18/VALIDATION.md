# Verification of the two handoff studies

The offline manifest preceded the first timed handoff, and the model manifest
preceded the first generating admission. The [validation receipt](validation.json)
records the two timestamps for each allocation, the freeze commits and the
digest of the preserved draft 0.4.

Exporting only the committed study files and their transport dependency at
`bfe9a35a` reproduced all 126 timing blocks and 72 model decisions offline.
Every model action agreed with exact-key lookup on the same notebook. The
independent single-cut reconstruction matched every final notebook. All seven
focused tests passed in that export.

The repository test runner reconciled all 1,524 discovered identities across
172 modules. On first execution 1,476 passed, 43 skipped, four failed and
one errored. The four failures used historical pytest wrappers with an
incomplete runtime at their original paths. Those unchanged tests passed with
the previously restored project runtime. One Windows file replacement failed
during a dry run and passed on a scoped repeat. Final coverage was 1,481
distinct passing identities and 43 skips. The receipt preserves both counts
and all five recheck identities.

The full scientific validator passed 276 check categories. The paper
built with 59 cited sources. A Git-object audit at `53426856` resolved all
4,721 document links, all 86 claims and all 111 catalog records without
uncommitted workspace files. Every generated catalog view matched the
committed registry. The [independent verifier](../../handoff_reuse/verification.py)
can replay both studies without a model or network.
