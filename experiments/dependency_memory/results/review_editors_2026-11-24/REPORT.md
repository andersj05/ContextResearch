# What did the next NetworkX editor need from review?

Eight of eight editors given the author's settled decision produced a patch that rejected the unsupported options and preserved ordinary conversion. Three of eight did so after reading the full thread, which included that same decision. Withholding just the final author message from the full thread gave zero of eight. All 24 returned a genuine method edit with a token receipt. None passed the complete 39-case upstream suite. [Editor-level results](summary.json)

| Review supplied to a fresh editor | Public behavior and regressions passed | All 39 upstream cases passed | Input tokens | Output tokens | Total tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Final author decision | 8/8 | 0/8 | 29,392 | 6,612 | 36,004 |
| Full thread through that decision | 3/8 | 0/8 | 47,440 | 6,937 | 54,377 |
| Same thread with the final message withheld | 0/8 | 0/8 | 46,296 | 5,607 | 51,903 |

The decision-only handoff won five scheduling blocks and tied three against the full thread. The prespecified one-sided sign calculation gives *p* = 0.03125 under exchangeability of independent fresh outputs. The full thread won three and tied five against the withheld-message control (*p* = 0.125). The narrower handoff used 2,256 fewer input tokens per editor and 33.8% fewer total tokens across its eight editors. A researcher identified the relevant message. Its selection cost is outside those totals. [Protocol](../../review_editors/PROTOCOL.md) · [Frozen schedule](freeze.json)

A post-run sensitivity check allowed success to vary by dispatch slot. Under a sharp null for the two arms being compared, hold every slot's outcome fixed and condition on the positions of the third arm. The frozen shuffle uses all six arm orders and doubles two distinct orders. Each allowed sequence has the same probability under that shuffle. Of the 72 conditional schedules for decision versus full, four had a margin at least as large as the observed five (*p* = 0.0556). For full versus withheld, the corresponding count was 4 of 24 (*p* = 0.167). Two enumerations agreed. Thus the primary threshold crossing depends on the exchangeability assumption. The observed behavioral difference is 62.5 percentage points on this one PR. [Conditional schedules and margins](order-sensitivity.json)

At this specific handoff the decision was the newest published message. Keeping the newest message by timestamp reproduced the decision-only packet byte for byte. At these observed averages, the token saving would cover about 2,297 selector tokens per editor, or 18,373 tokens for a single selection reused by all eight. This is a break-even calculation. Selection accuracy and cost on other reviews remain unmeasured. [Packet identity check](../../review_editors/test_review_editors.py)

## What changed in the patch?

The original issue concerned rotation attributes on a planar embedding converted to an ordinary graph. The incumbent method already removed those attributes. An early reviewer wanted the optional live view retained. The final author message agreed that requesting a view or reciprocal conversion should raise an exception. Each editor received the same issue report and complete incumbent method. The only treatment was the supplied review. The full packet included all 14 publicly available review, inline and conversation messages through the author’s last edit at 08:34:33 UTC on December 7, 2024. The first production commit implementing the decision followed at 08:42:17 UTC. [Decision packet](decision.txt) · [Full packet](full.txt) · [Withheld-message packet](without.txt)

Four full-thread editors added explicit exceptions. One of those four also broke default graph construction by using the graph class without instantiating it. That patch failed both upstream default-conversion cases and both copy checks. The other three passed the public behavior grade. All eight decision-only patches accepted explicit false arguments, rejected all three true-argument combinations and preserved graph structure, independent copies and caller-owned edge attributes. [Full-thread submission with the default regression](episodes/b06-full.json) · [Named grades](grades.json.gz)

The upstream tests also specified an exception class and a message pattern absent from the decision. Every editor missed at least the class requirement. The patches that explicitly rejected the options chose NetworkX exceptions. Removing only the upstream message matcher kept the same graph, three argument combinations and required ValueError. This yielded zero fully passing submissions in each arm. [Wording check](../../review_editors/WORDING.md) · [Regrade](wording.json.gz)

## Could the submitted methods be made acceptable?

After inspecting the returned code, we changed only existing exception guards, retaining each guard condition and execution path. Switching the exception class alone made one full-thread patch pass all 39 upstream cases. Standardizing only the message made none pass. Correcting both details made all 11 behaviorally passing submissions clear the original upstream grade. The full-thread patch with broken default conversion still failed. Methods that retained the old behavior had no qualifying guard to change. These outcomes come from edits made with knowledge of the grader. [Follow-up design](../../review_editors/FOLLOWUP.md) · [Named intervention results](compatibility.json.gz)

| Upstream passes after the offline change | Decision | Full | Without final message |
| --- | ---: | ---: | ---: |
| Original submission | 0/8 | 0/8 | 0/8 |
| Exception class only | 0/8 | 1/8 | 0/8 |
| Message only | 0/8 | 0/8 | 0/8 |
| Exception class and message | 8/8 | 3/8 | 0/8 |

The first scheduled editor supplied a working conversion and both guards. Its diagnostics already named the corresponding options. In the exported version, the guards raise ValueError, the Raises section names that type, and each diagnostic ends in a period that satisfies the historical matcher. The patch targets the pre-decision commit. [Applicable unified diff](first-editor.patch) · [First editor’s original submission](episodes/b01-decision.json)

Applying that diff with Git to another clean checkout passed all 36 incumbent cases, all 39 final upstream cases and all nine additional behavioral and diagnostic checks. We then compared the patched method with the accepted method on the graph atlas shipped in that checkout. Of 1,253 atlas graphs, 1,016 were planar. All 5,080 paired calls on those graphs matched on the specified outcomes. The two copy calls covered topology, rotation attributes, caller metadata on opposite half-edges and independence of nested data. The other three calls covered the exception class, the named flag and the upstream pattern. The 237 nonplanar graphs were recorded as ineligible. The accepted implementation gives a longer explanation for the reciprocal option. These execution checks do not score documentation quality or enumerate every embedding of a graph. [Clean patch application](export-check.json.gz) · [Atlas test design](../../review_editors/ATLAS.md) · [Every atlas ID](atlas.json.gz)

## Scope and accounting

This is one known public reversal, one method and one subscription model, gpt-5.6-luna at low effort. Each editor had a fresh, tool-free, one-turn native thread and an empty working directory. Model training exposure and the server-side weight revision are unknown. Repetition within this PR measures variability in the next submitted method. The study supplies no estimate of the frequency of reversals, the accuracy of automatic decision selection or the effect across PRs. [Historical source and review anchors](public.json)

There were 24 editor calls and one separate transport calibration. The editors used 142,284 total tokens. The calibration used 4,907. Cached input is included in input and reasoning tokens in output. The three arms reported 7,552, 7,808 and 4,096 cached input tokens, respectively. Subscription dollars were unmeasured. The source checkout and grader controls passed qualification before editor dispatch. Across 24 distinct modules including the two controls, every one of 1,152 named case verdicts matched on separately extracted checkouts. [Control results](controls.json.gz) · [Independent run](repeat.json.gz)

Run `python -m experiments.dependency_memory.review_editors.analysis` from the repository root to reconstruct the original patches and denominators from the saved receipts and archived incumbent module. Add `--rerun` with the pinned runtime and full public source archives available to execute the grades and wording check afresh. Run `python -m experiments.dependency_memory.review_editors.compatibility` for the intervention table. [Pinned incumbent module](source/planarity.py.gz) · [NetworkX license](source/NETWORKX-LICENSE.txt) · [Public source commit](https://github.com/networkx/networkx/commit/fee3140b7dada53e0aeef5bf48b1eb7538d4a5ad)

The `candidate` and `atlas` modules in the same package accept `--rerun` to reapply the diff and repeat their checks. The atlas data file in the pinned archive has SHA-256 `73fc416df0164923607751cb759f4ae81deb5f6550bf25be59c86de3b747e41d`. [Pinned atlas loader](https://github.com/networkx/networkx/blob/fee3140b7dada53e0aeef5bf48b1eb7538d4a5ad/networkx/generators/atlas.py)

A clean Git export reproduced the study summary and all intervention counts from committed evidence alone. Fresh reruns also reproduced every original and wording-only grade, all 1,632 named verdicts on the 34 additional exception-intervention modules, and every incumbent, final and atlas verdict for the exported patch.
