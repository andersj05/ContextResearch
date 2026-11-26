# Evidence tables

The primary outcome is a patch passing every held-out input for its review. Held-out totals include a whole input family never disclosed to editors. Counts below are per patch unless labeled inputs.

| Review | Training | Feedback panel | Held out | Reserved family (size) | Memory observed on |
| --- | ---: | ---: | ---: | --- | --- |
| [jsvine/pdfplumber #338](https://github.com/jsvine/pdfplumber/pull/338#discussion_r561878210) | 12 | 22 | 30 | adjacent-disjoint-edges (8) | historical pre-fix code |
| [dgilland/pydash #188](https://github.com/dgilland/pydash/pull/188#discussion_r1155110628) | 15 | 29 | 36 | tuple-records (8) | historical pre-fix code |
| [Suor/funcy #64](https://github.com/Suor/funcy/pull/64#discussion_r176694020) | 16 | 30 | 36 | single-default (6) | historical pre-fix code |
| [astanin/python-tabulate #319](https://github.com/astanin/python-tabulate/pull/319#issuecomment-2053623859) | 14 | 28 | 36 | colored-float (8) | historical pre-fix code |
| [jpvanhal/inflection #40](https://github.com/jpvanhal/inflection/pull/40#pullrequestreview-388518323) | 17 | 32 | 39 | capitalized-controls (8) | inflection-40-a2 |
| [un33k/python-slugify #148](https://github.com/un33k/python-slugify/pull/148#issuecomment-1934714421) | 16 | 29 | 37 | same-key-different-translation (8) | historical pre-fix code |

## Natural proposals

Fractions give held-out passes among returns decoded as code or a permitted action. A decoded module that fails Python compilation fails the grade. The all-assigned analysis also counts missing or undecodable answers as failures. The two hash-deduplicated rows take one predetermined proposal per distinct source or behavior within review. [All assignments](assigned-outcomes.json) · [Compile-before-accept replay](compile-gate.json)

| Population | Proposed | Before final edit | Failure totals | Change counts | Changed inputs |
| --- | ---: | ---: | ---: | ---: | ---: |
| All requested | 48 | 35/46 | 37/46 | 40/46 | 37/46 |
| First wave | 24 | 17/23 | 17/23 | 20/23 | 18/23 |
| Extension | 24 | 18/23 | 20/23 | 20/23 | 19/23 |
| Distinct source | 45 | 34/45 | 36/45 | 39/45 | 36/45 |
| Distinct behavior | 9 | 6/9 | 5/9 | 7/9 | 5/9 |
| At least one new panel failure | 3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Distinct behavior with a new failure | 1 | 0/1 | 0/1 | 0/1 | 0/1 |
| No new panel failure | 43 | 35/43 | 37/43 | 40/43 | 37/43 |
| Passed memory and entire panel | 35 | 35/35 | 34/35 | 35/35 | 34/35 |
| No new failure and an observed check still fails | 8 | 0/8 | 3/8 | 5/8 | 3/8 |
| jsvine/pdfplumber | 8 | 8/8 | 8/8 | 8/8 | 8/8 |
| dgilland/pydash | 8 | 8/8 | 8/8 | 8/8 | 8/8 |
| Suor/funcy | 8 | 8/8 | 8/8 | 8/8 | 8/8 |
| astanin/python-tabulate | 8 | 1/8 | 1/8 | 2/8 | 0/8 |
| jpvanhal/inflection | 8 | 2/6 | 4/6 | 6/6 | 5/6 |
| un33k/python-slugify | 8 | 8/8 | 8/8 | 8/8 | 8/8 |

## Effects of the final turn

| Main arm | Joint passes | Reserved family passes | Previously incomplete, now complete | Previously complete, now incomplete | Fewer / more private errors than proposal |
| --- | ---: | ---: | ---: | ---: | ---: |
| counts | 37/46 | 39/46 | 3 | 1 | 3 / 7 |
| change-counts | 40/46 | 40/46 | 5 | 0 | 5 / 6 |
| changed-inputs | 37/46 | 38/46 | 3 | 1 | 4 / 8 |

## Matched discordances on full withheld success

| Population | First arm | Second arm | First alone | Second alone | Both | Neither |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| all | counts | changed-inputs | 1 | 1 | 36 | 8 |
| all | change-counts | changed-inputs | 3 | 0 | 37 | 6 |
| exposed | counts | changed-inputs | 0 | 0 | 0 | 3 |
| exposed | change-counts | changed-inputs | 0 | 0 | 0 | 3 |
| no_new_failure | counts | changed-inputs | 1 | 1 | 36 | 5 |
| no_new_failure | change-counts | changed-inputs | 3 | 0 | 37 | 3 |
| behavior_sha256 | counts | changed-inputs | 0 | 0 | 5 | 4 |
| behavior_sha256 | change-counts | changed-inputs | 2 | 0 | 5 | 2 |
| behavior_sha256_exposed | counts | changed-inputs | 0 | 0 | 0 | 1 |
| behavior_sha256_exposed | change-counts | changed-inputs | 0 | 0 | 0 | 1 |

## Selecting an existing source (natural candidates)

| Policy | Selected proposals | Held-out passes | Total held-out errors | Selected despite a newly broken private input |
| --- | ---: | ---: | ---: | ---: |
| counts | 42/46 | 35 | 41 | 3 |
| strict | 42/46 | 35 | 41 | 3 |
| preservation | 39/46 | 35 | 50 | 0 |

Counts and preservation disagreed 3 times. Of those proposals, 3 improved, 0 worsened and 0 tied the historical source's total private errors. 3 broke a previously passing private input.

## Selecting an existing source (control candidates)

| Policy | Selected proposals | Held-out passes | Total held-out errors | Selected despite a newly broken private input |
| --- | ---: | ---: | ---: | ---: |
| counts | 5/5 | 0 | 20 | 4 |
| strict | 5/5 | 0 | 20 | 4 |
| preservation | 0/5 | 0 | 56 | 0 |

Counts and preservation disagreed 5 times. Of those proposals, 5 improved, 0 worsened and 0 tied the historical source's total private errors. 4 broke a previously passing private input.

## Diagnostic controls

| Review and origin | Proposed | Before final edit | Failure totals | Change counts | Changed inputs |
| --- | ---: | ---: | ---: | ---: | ---: |
| pdfplumber-table-order (historical) | 1 | 0/1 | 1/1 | 1/1 | 1/1 |
| pydash-to-dict (constructed) | 1 | 0/1 | 1/1 | 1/1 | 1/1 |
| funcy-64 (constructed) | 1 | 0/1 | 1/1 | 1/1 | 1/1 |
| tabulate-319 (acquisition) | 1 | 0/1 | 0/1 | 0/1 | 0/1 |
| inflection-40 (constructed) | 1 | 0/1 | 0/1 | 0/1 | 1/1 |
| Pooled controlled cases | 5 | 0/5 | 3/5 | 3/5 | 4/5 |

## Corrected tabulate memory

| Population | Proposed | Before final edit | Failure totals | Change counts | Changed inputs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fresh corrected-memory sensitivity | 4 | 0/4 | 0/4 | 0/4 | 0/4 |

## Persistent failures

| Arm | Fresh final editors | Shown failure fixed | All private checks pass |
| --- | ---: | ---: | ---: |
| totals | 2 | 0 | 0 |
| example | 2 | 1 | 0 |

## Time and tokens

Times are wall seconds per fresh editor including startup. The within-stage span overlaps four editors and includes gaps between waves. The overall span also includes grading and preparation between stages. Currency charges are unavailable on the subscription.

| Stage | Admitted | Answers | Metered | Total tokens | Summed editor seconds | Median editor seconds | Elapsed span, seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| acquire | 12 | 12 | 12 | 56,134 | 260.0 | 21.226 | 83.439 |
| all | 234 | 234 | 234 | 1,250,944 | 4,774.0 | 19.908 | 2574.346 |
| calibration | 1 | 1 | 1 | 2,542 | 5.6 | 5.592 | 5.592 |
| control | 15 | 15 | 15 | 94,545 | 349.3 | 25.357 | 124.565 |
| control/change-counts | 5 | 5 | 5 | 30,998 | 118.8 | 25.357 | 124.493 |
| control/changed-inputs | 5 | 5 | 5 | 32,658 | 114.3 | 21.722 | 121.968 |
| control/counts | 5 | 5 | 5 | 30,889 | 116.3 | 26.594 | 123.171 |
| extension | 24 | 24 | 24 | 114,120 | 491.1 | 20.042 | 159.532 |
| final | 138 | 138 | 138 | 761,455 | 2,604.2 | 16.224 | 940.132 |
| final/change-counts | 46 | 46 | 46 | 253,540 | 857.7 | 16.117 | 904.322 |
| final/changed-inputs | 46 | 46 | 46 | 255,216 | 883.3 | 18.058 | 910.381 |
| final/counts | 46 | 46 | 46 | 252,699 | 863.2 | 16.105 | 940.122 |
| first | 24 | 24 | 24 | 115,720 | 551.2 | 23.246 | 183.843 |
| persistent | 4 | 4 | 4 | 23,287 | 124.1 | 32.01 | 32.601 |
| persistent/example | 2 | 2 | 2 | 11,961 | 64.6 | 32.322 | 32.599 |
| persistent/totals | 2 | 2 | 2 | 11,326 | 59.5 | 29.74 | 31.975 |
| replacement | 4 | 4 | 4 | 19,379 | 108.9 | 26.163 | 32.358 |
| replacement-final | 12 | 12 | 12 | 63,762 | 279.6 | 23.195 | 76.882 |
| replacement-final/change-counts | 4 | 4 | 4 | 21,225 | 93.8 | 23.79 | 73.075 |
| replacement-final/changed-inputs | 4 | 4 | 4 | 21,175 | 89.7 | 23.195 | 49.133 |
| replacement-final/counts | 4 | 4 | 4 | 21,362 | 96.1 | 23.918 | 76.854 |

[Individual source grades](final-grades.json.gz) · [Primary and control summaries](results.json) · [Actual selective-retry replay](routing.json) · [Frozen protocol](../../guard_feedback/PROTOCOL.md)
