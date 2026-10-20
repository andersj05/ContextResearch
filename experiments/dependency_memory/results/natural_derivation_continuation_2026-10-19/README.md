# Natural derivation follow-up — completed results with one preserved unknown

**The fresh natural-error test does not confirm replication.** On 12 genuine
local framing errors, editing the erroneous assertion scores **6/12 versus
2/12** for keeping the exact original failed record: +33.33 percentage points,
four edit-only successes and zero keep-only successes, paired p=0.125. This
small, non-prespecified sensitivity subset falls below the frozen 40-pair gate.
Answer-only also scores 6/12; removal scores 9/12. These observations do not
establish a specific advantage for correcting the derivation.

GPT-5.6 Luna low, through the existing subscription, completed **1,700 durable
admissions: 1,699 received replies and one preserved timeout**. Every planned
identity was admitted exactly once; none remains unsent. The 768 fresh unhinted
initials yield **461 correct, 306 valid wrong and one invalid**. Natural means
model-generated mistakes on authored mathematical tasks, not natural workflows.
All 768 underlying parameter tuples are distinct from earlier subset-task
records as well as prior prompt strings; see [freshness audit](freshness_audit.json).

## All repair conditions

| Condition | All valid natural mistakes | Frozen screen matches | Genuine local errors |
|---|---:|---:|---:|
| Keep original wrong answer and explanation | 140/306 | 2/14 | 2/12 |
| Same wrong answer, deterministic frame edit | Not allocated outside screen | 8/14 | 6/12 |
| Keep wrong answer only | 147/306 | 6/14 | 6/12 |
| Remove wrong answer and explanation | 153/305, one unknown | 9/14 | 9/12 |

Denominators are received replies. All 931 received repairs are schema-valid.
Every arm keeps the full task facts. Edited records preserve the original wrong
answer and every numeric explanation token. Edits concern one local assertion;
the remaining arithmetic and entire explanation are not certified correct.

The original primary retains **all 14 lexical matches**, including two false
positives identified in [the review before any repair](../natural_derivation_repairs_2026-10-19/pre_repair_screen_review.json).
It scores 8/14 versus 2/14: six edit-only, zero keep-only, two both correct,
six both wrong; +42.86 points, exact/conservative p=0.03125. It **fails the
prespecified replication criterion** because 14 is below 40; moreover, the
screen does not identify a pure cohort of erroneous assertions. The historical
`targeted_errors` and `frame_fixed` fields retain the frozen schema names; they
do not certify all 14 records as genuine errors or corrections.

The two false positives matter: one edit incorrectly changes legitimately
nondecreasing second offsets to strictly increasing; the other incorrectly
changes a legitimate residue multiset to a subset. Both yield correct final
answers in the edited condition, while keep, answer-only and removal score
0/2. These two cases contribute two of the six primary discordant successes.
This is a descriptive diagnostic, not evidence that mathematically incorrect
edits generally help. The genuine-error subset and its membership were fixed
before repair outcomes; its analysis was not specified before initial sampling.

Across every valid natural mistake, the paired descriptive contrasts are:

| Contrast | Complete pairs | A-only / B-only | Difference | Conservative exact p |
|---|---:|---:|---:|---:|
| Answer-only minus keep | 306 | 69 / 62 | +2.29 points | 0.600295 |
| Removal minus keep | 305 | 80 / 67 | +4.26 points | 0.322308 |
| Answer-only minus removal | 305 | 61 / 67 | -1.97 points | 0.658701 |

Removal-minus-keep completion bounds are +4.25 to +4.58 points over all 306
eligible tasks. Unknowns are not scored wrong. The broad controls show no clear
advantage and cannot replace the targeted primary. No old study is pooled.
Related parameter variants, unpinned provider sampling and one selected task
family limit generalization and exact-test interpretation. No native compaction,
private-reasoning mechanism, novelty or deployed-harness improvement is measured.

## Interruption and immutable evidence

The [original repair phase](../natural_derivation_repairs_2026-10-19/README.md)
honors its frozen stop rule at **116 admissions: 115 replies and one unknown
180-second timeout**, `natural-L3-075--remove`. All in-flight work drains. Its
journal, receipts and analysis stay unchanged and that identity is never resent.

The separately committed [manifest](manifest.json) allocates only the **816
never-admitted requests**. Its [post-interruption amendment](../../natural_derivation/PROTOCOL_CONTINUATION.md)
changes handling of future declared local timeouts while keeping them unknown,
with a ten-cumulative-unknown stop. It preserves the 932-repair total, initial
cohort, inputs, within-task order, model, 180-second limit and endpoints.
This was an administrative amendment after interruption, not the unchanged
original protocol. All 816 continuation requests receive replies; no new
unknowns arise. [Verification](verification.json) checks the disjoint union,
parent bindings, independent grades and peak eight requests in flight.

An initial export check also detects three Unicode-containing review-only text
copies read with the Windows cp1252 default. The frozen review file is preserved.
[The encoding audit](review_encoding_audit.json) records strict reversible
restoration of six fields to the exact UTF-8 manifest text. Actual actor inputs,
model outputs, numeric tokens, classifier decisions, membership and outcomes
are unchanged. This is a review-copy defect, not a new intervention or repaired
model observation.

## Accounting and checks

| Received usage counter | Initial phase | Repairs, including original and continuation | Total |
|---|---:|---:|---:|
| Input tokens | 2,012,928 | 2,490,909 | 4,503,837 |
| Cached input, subset of input | 1,662,848 | 2,054,656 | 3,717,504 |
| Output tokens | 1,189,082 | 1,776,473 | 2,965,555 |
| Reasoning, subset of output | 1,114,061 | 1,694,721 | 2,808,782 |

Initial collection takes 24.58 minutes; repair collection periods sum to 36.98
minutes, excluding the administrative review gap. Summed request time is
28,711.41 seconds across parallel requests. Unknown-call usage, actual
subscription debit/dollars, provider weight revision and sampling seeds are
unavailable. No API billing route, fallback, retry or extra task was introduced.

- [Independent audit](independent_audit.json): separate strict JSON parsing,
  original/transformed-coordinate gold checks, actual input masks, numeric-token
  preservation, exact paired cells and independent signed-coin/missing-score
  calculations; all known usage counters reconcile.
- [Readable-export validation](export_validation.json): all **768 task details
  and 1,700 exact response/unknown records** are HTML-decoded and compared with
  the JSON export, original source files and hashes.
- [Full offline coverage](offline_validation.json): **1,105 passes and 14 skips
  across 1,119 unique tests**. Eight initial localhost sandbox errors pass the
  exact unchanged outside-sandbox recheck; both outcomes are retained.
- [Scientific validation](scientific_validation.json): all **259 categories
  pass**. The 75-claim paper and its 48-source assembly remain unchanged.

The complete readout contains every initial success, wrong answer, invalid,
unclassified error, screen decision, original/corrected visible text, controlled
request, model reply, unknown, usage counter, parameter and arm-position table.
Generate it into a **fresh output directory** without model calls:

```powershell
python -m scripts.export_natural_derivation --initials experiments/dependency_memory/results/natural_derivation_initials_2026-10-19 --repairs experiments/dependency_memory/results/natural_derivation_repairs_2026-10-19 --continuation experiments/dependency_memory/results/natural_derivation_continuation_2026-10-19 --output build/natural-derivation-review-copy
python scripts/validate_natural_readout.py --directory build/natural-derivation-review-copy --output build/natural-derivation-review-copy/validation.json
```

The [exporter](../../../../scripts/export_natural_derivation.py) and
[completeness checker](../../../../scripts/validate_natural_readout.py) are
read-only with respect to the scientific evidence. Never restart a started
collection. [All earlier studies and results](../inspectable_review_2026-10-19/README.md)
remain separate and closed.
