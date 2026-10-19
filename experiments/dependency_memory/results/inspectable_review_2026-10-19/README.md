# All inspectable test results — October 19 review

This review covers the six October 16 inspectable model phases, the new
[240-task explanation study](../explanation_ablation_continuation_2026-10-19/README.md)
and the separate [48-task authored-frame probe](../frame_probe_2026-10-19/README.md).
The natural-failure report contains discovery/confirmation results, every contrast,
the administrative interruption and all seven preserved unknowns. Its original
and continuation phases are combined only after checking disjoint identities;
their shared tasks and old responses are never counted as new calls twice.

The [export audit](audit.json) records the complete accounting totals. The
review/export makes zero model calls. Synthetic walkthroughs are excluded.
These call totals are accounting, not independent task samples or pooled effects.

New work: **828 admissions, 821 received replies, seven preserved unknowns**.
The authored probe's primary valid-versus-flawed derivation contrast is
33/48 versus 20/48 (+27.08 points, paired p=0.0191573), meeting its scoped
candidate criterion. The natural-failure study does not confirm any of its four
contrasts. With earlier phases included there are **1,339 admissions, 1,330
received replies and nine unknowns**, all individually retained. Authored records,
natural failures, repeats and earlier studies remain separate.

## Earlier results, kept separate

All **509 received replies and two unknowns** from these six phases pass fresh
receipt verification and independent prompt-derived checks. Their original
reports and frozen protocols remain authoritative.

| Phase | Model / effort | Received / unknown | Initial correct | Keep | Remove |
|---|---|---:|---:|---:|---:|
| [GPT-5.5 pilot](../inspectable_gpt55_2026-10-16/README.md) | GPT-5.5 medium | 0 / 1 | Unavailable | Unavailable | Unavailable |
| [Simple pilot](../inspectable_luna56_low_2026-10-16/README.md) | GPT-5.6 Luna low | 30 / 0 | 21/24 | 3/3 | 2/3 |
| [Math original phase](../inspectable_math_v1_2026-10-16/README.md) | GPT-5.6 Luna low | 3 / 1 | 0/1 | 0/1 | 0/1 |
| [Math continuation](../inspectable_math_v1_continuation_2026-10-16/README.md) | GPT-5.6 Luna low | 42 / 0 | 12/22 | 4/10 | 3/10 |
| [120-task math batch](../inspectable_math_batch_2026-10-16/README.md) | GPT-5.6 Luna low | 230 / 0 | 65/120 | 17/55 | 20/55 |
| [Six-repeat study](../inspectable_math_repeats_2026-10-16/README.md) | GPT-5.6 Luna low | 204 / 0 | No new initials | 57/102 | 52/102 |

The two math-pilot phases form one fixed 24-task cohort: 12/23 known initials,
one unknown, keep 4/11 and remove 3/11. Do not add the continuation's task list
as independent new tasks. The repeated study contains 17 original failures
sampled six times per condition; it does not contain 102 new math problems.

The parent batch has no clear aggregate advantage (exploratory exact paired
p=0.663624). Its favorable modular-counting contrast did not repeat: both arms
score 40/84 in the repeat study. Rotational coloring favors keeping 17/18 versus
12/18, with only three distinct original tasks. These are selected authored
examples, not a general retention rule, equivalence or native-compaction gain.

## Historical motivation, checked mathematically

The selected `subsets-L1-01` example has exactly **13** solutions. With ordered
nonconsecutive elements x_i, setting y_i = x_i - (i-1) gives **strictly increasing**
transformed coordinates. The failed model explanation instead allows equal
coordinates, changing the problem to a multiset count. That wrong problem has
exactly **57** solutions under the same transformed sum constraint.

The original wrong answer was 38. The six saved kept repairs answer 51, then
57 five times; all six removed repairs answer 13. Thus five repairs reach the
exact count of the wrong mathematical object, rather than merely copying the
initial number. This is a post hoc offline count of a previously selected case,
not additional model outcomes, proof of an internal mechanism or a generalization
claim. The [export source](../../../../scripts/review_inspectable_results.py)
rechecks the direct count, strict-coordinate count, incorrect multiset count and
every cited saved answer.

## Complete local replay/export

Generate an expandable HTML report and portable JSON containing every task,
visible response, exact actor request, evaluator grade and safe metadata:

```powershell
python -m scripts.review_inspectable_results --include-explanation --output build/inspectable-results-new/natural
python -m scripts.export_frame_probe --run experiments/dependency_memory/results/frame_probe_2026-10-19 --output build/inspectable-results-new/frames
python -m scripts.build_inspectable_readout --root build/inspectable-results-new
```

Choose a new directory: export refuses to overwrite files. Generated previews
stay in ignored `build/`; original model evidence stays at the registered stable
result paths. The HTML and JSON are convenience exports, not new observations.
The combined index leads to both detailed reports; discovery and confirmation remain
separate, and every earlier phase remains individually labeled. Unknowns have
no invented answer or usage. Brief explanations are visible justifications,
not private reasoning. Source and receipt hashes are included in the export.

The separate [summary checker](../../../../scripts/audit_explanation_summary.py)
independently parses new responses, tabulates paired outcomes, computes exact
p-values by signed-coin polynomial convolution, exhaustively fills missing
repair scores and checks Holm ranks. Its certificate is linked from the new
study report. No experiment allocation is reopened by replay or export.

## Model access

The user explicitly selected GPT-5.6 Luna low for this continuation. The
[October 19 account catalog](catalog.json), read outside the workspace sandbox
with zero generating requests, omits GPT-5.5 and lists the selected Luna model.
Official [OpenAI documentation](https://learn.chatgpt.com/docs/changelog), read
October 19, dates GPT-5.5 retirement from Codex with ChatGPT sign-in to October
14 at 19:00 UTC; API-authenticated sessions are unaffected. This is consistent
with the old failed attempt, but does not retrospectively identify that
request's unspecified provider error. Public API listing does not establish
this account's API access. No API key or API billing route was introduced.
