# Code navigation development showcase

This package contains offline demonstrations of five implemented Python source
navigation commands. No new model requests, provider tokens, patch-success trials
or monetary measurements are added. The five older base archives are development
inputs and are not held out.

Read the [tool guide](../../code_navigation/README.md),
[development protocol](../../code_navigation/PROTOCOL.md) and
[design sources](../../code_navigation/SOURCES.md). The detailed results are
[development checks](development_checks.json). The showcase document is generated
from these saved outputs by the repository's document builder.

All **30 CLI invocations pass** the documented execution/response checks: five
commands on each of five reused base snapshots and one authored example. Every
response is at most 12,000 serialized UTF-8 bytes. The [focused test log](focused_tests.txt)
records **21 passing invariant tests**. Source and archive hashes are retained.

| Requested definition | Original file bytes | Returned source bytes | Complete response bytes |
|---|---:|---:|---:|
| running_mean | 46,441 | 2,112 | 7,771 |
| constrained_batches | 174,587 | 2,721 | 8,835 |
| interpose | 27,697 | 919 | 4,424 |
| partition_all | 27,618 | 1,497 | 5,028 |
| SpooledStringIO.seek | 17,991 | 2,598 | 7,388 |

These are selected reading packets under incomplete static analysis, not proofs
of complete semantic context or provider-token reductions. Different selection
rules prevent treating the original full-file fallback as a matched efficacy
baseline. The four requested rolling-window edits form one coordination group;
their static dependency-range union is 7,707 bytes versus 11,621 when counted
separately. This excludes imports and all interaction overhead.

Negative observations remain visible: DEV2 has no resolved impact links. The
spooled-stream query's twelve displayed test candidates are all lexical, with
possible unrelated receivers and inherited-test collection uncertainty. The
authored example demonstrates explicit import aliases and direct/indirect test
paths, but does not represent an unseen production task.

The first focused-test attempt was blocked by Windows sandbox temporary-directory
permissions before test assertions. Fixtures were moved to a dedicated workspace
temporary directory. The next run exposed a prefix-search gap, which was fixed;
the focused suite then passed. These are prototype development iterations, not
discarded model episodes.

A final review corrected local-import and global-write shadowing so those names
cannot produce falsely resolved module-level references. The final focused suite
and all saved demonstrations were rerun after that correction. The
[artifact verification](artifact_verification.json) records five CLI checks from
the extracted portable download, four passing example tests, final source and
artifact hashes, and visual inspection of all eight PDF pages.

The [repository test verification](offline_test_verification.json) accounts for
all 1,194 discovered test IDs: 1,180 pass and 14 skip after a targeted environment
recheck. The initial run's eight errors were all an existing dashboard test
module's localhost requests blocked by the sandbox (WinError 10013). The same
eight tests pass outside that sandbox; both logs and the original full-suite
summary are retained. The final 21 navigation tests were also rerun after the
last source correction.

The [full scientific validator](repository_validation.json) passes all 259 check
categories. The [navigation validation](navigation_validation.json), experiment
index freshness check, paper build, and whitespace check also pass. No scientific
certificate, manuscript claim, or prior model outcome was changed by this work.
