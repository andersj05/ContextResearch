# Reproducing the paper

The [expanded December 9 release](https://github.com/andersj05/ContextResearch/releases/tag/harness-expanded-2026-12-09) provides all three PDFs, the [editable source and data ZIP](https://github.com/andersj05/ContextResearch/releases/download/harness-expanded-2026-12-09/harness-design.zip), and SHA-256 digests. Its notes link to the exact Git revision containing the distributed files. The numbered archive citation in the paper identifies the earlier observations at revision `28d8e416`.

Upload the source ZIP to Overleaf and set `main.tex` as the main document, or extract it locally and run `tectonic main.tex`. With pdfLaTeX, run `pdflatex main.tex` until the cross-references settle. The ZIP includes the vector figures and the official `neurips_2026.sty` file, used in preprint mode. The article can be typeset without running Python. [Template distributed by NeurIPS](https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip)

The technical companion contains the detailed proofs, proposed studies, archive calculations and proof index. To build it from the same ZIP, select `technical-supplement.tex` as the Overleaf main document or run `tectonic technical-supplement.tex` locally. The article builds as `main.pdf` and is distributed as `harness-design.pdf`. Both documents build independently and link to the published edition. [Technical companion source](technical-supplement.tex) · [Technical companion PDF in the repository](../../output/pdf/technical-supplement.pdf)

The one-page routing note *What is a better first choice worth?* works through a two-route example. At 72% first-choice accuracy the model finishes more jobs than the fixed rule, but its fee still raises operating cost. To typeset it from the same ZIP, select `routing-supplement.tex` as the Overleaf main document or run `tectonic routing-supplement.tex` locally. [Routing source](routing-supplement.tex) · [Routing PDF in the repository](../../output/pdf/routing-supplement.pdf)

To rebuild the ZIP from a repository checkout, run `python scripts/package_harness_paper.py` from the repository root. It reads the manuscript, checkers, protocol, proof sources and recorded data and writes `output/overleaf/harness-design.zip`. OpenAI Codex assisted with drafting and revising the manuscript and running the documented checks.

## Exact calculations

The article’s sole numbered theorem gives sharp bounds for making review optional. The companion presents the other sixteen numbered results, S1–S16, and collects the proofs on visited histories, fitted models, missing outcomes and paired inference. The article also derives the research-help comparison, works through the diagnostic purchase and visits the four-verdict memory example, whose two-bit optimum has a separate exhaustive certificate. [Proof table](references.tex) · [Visited histories](dynamics.tex) · [Fitted models](stability.tex) · [Missing outcomes](measurement.tex) · [Paired inference](inference.tex) · [Memory handoff](memory-application.tex)

Fifteen distinct results have Lean formalizations. The workload purchase and missing-outcome propositions have written proofs and exact checks on finite examples. In the `lean` directory, run `python check.py` after fetching the [pinned dependencies](lean/README.md). The December 9 build with Lean 4.24.0 passed. The audit followed the dependencies of 508 theorem declarations across 29 proof modules, including declarations generated during elaboration. It found three axioms, `propext`, `Quot.sound` and `Classical.choice`.

For the optional-review result, `sharp_extremes` verifies both ways of allocating a fixed mass of errors to strata in order of repair value. `attain_between` proves that every intermediate value is attainable, and `retire_check_iff` characterizes a strict saving for every allocation. The paper constructs a joint law for draft grades and check outcomes from each allocation. With perfect review at 0.10 loss units, a unit loss per missed error, no decision overhead and half the reviews skipped, optional review saves five units in fees per hundred jobs. At 90% first-pass accuracy its net saving ranges from −5 to +5. At 95% the worst case breaks even. At 96% the net range is +1 to +5, with four additional errors per hundred in the worst case. [Proof and assumptions](capability.tex) · [Lean declarations](lean/Harness/CheckRetirement.lean)

The rule for buying early advice follows from the expert-timing and installation results. The shared-attention recursion is a second written application of backward induction. Spending the one slot on today’s brief saves 0.01. Saving it for tomorrow permits four choices. Their expected savings are 0 for never asking early, −0.01 for asking only with one investigator, +0.015 for asking only with two, and +0.005 for asking with either. These values average the two equally likely staffing levels. Randomizing averages the five policy values, so the best possible saving is 0.015. [Derivation and assumptions](expert.tex)

Run the following in the extracted source bundle with Python 3.11 or later.

~~~sh
python design_checks.py
python check_certificates.py
python check_workload.py
python measurement_checks.py
~~~

The design program enumerates four immediate actions, sixteen test-contingent plans, and four installations. It compares the exact costs across all breakpoints and intervening regions and reports per-job losses and total installation costs. Its output is recorded in `replication-results/design-optimum.json` in the ZIP.

The certificate program uses rational arithmetic. In the diagnostic example, it reconstructs the prior and the three signals, enumerates admissible choices and posterior splits, and checks matching lower affine bounds. The theorem keeps the menus and statewise plan losses fixed when comparing signals. The program also computes the risks of early and late assignments by summing over possible source answers, including the observable fallback in the execution example. Its JSON output is recorded in `replication-results/exact-certificates.json` in the ZIP. [Diagnostic comparison](information.tex)

The workload check compares the piecewise-affine calculation with independent enumeration over 36 combinations of fixture and prior. It checks 1,532 knot and midpoint cases and 27 reference workload mixes. The measurement check compares bounds for 81 pairs of routing policies, reproduces three worked intervals and constructs two feedback scenarios with the same observed outcomes. Compare the JSON output with `replication-results/workload-checks.json` and `replication-results/measurement-bounds.json`, respectively. Both scripts require only Python's standard library.

The December 8 workload output also enumerates post-test decisions under two joint laws with the same marginal accuracies. With model errors concentrated on flagged medium-risk jobs, the best tested and untested policies each cost 0.20 there. A second check varies the test price around 0.02075 at perfect model accuracy. Both are exact calculations on constructed workloads.

## Two successive memory limits

The ZIP includes the original programs from `experiments/dependency_memory/` in `memory/` and the two original JSON certificates from that directory's `results/` in `replication-results/`. Its `research/` directory contains the September 16 construction and the September 19 search reduction. Together they specify the information available at each handoff and why the enumeration covers every feasible plan. All seven files retain their bytes from repository revision `28d8e416`.

From the root of the extracted ZIP, run these standard-library checks.

~~~sh
python memory/compatibility.py
python memory/test_exact_chain.py
~~~

Compare `memory/results/compatibility_certificate.json` with `replication-results/compatibility_certificate.json` as parsed JSON. The compatibility program grades the three-bit construction on all 192 cases and finds error 1/4. It also checks that every way of attaining this error requires at least eight first-stage states. The tests independently grade a two-bit construction with 54 errors on the same 192 cases and check the search on smaller instances.

To verify optimality at two bits, run the full search with Clang on the executable path.

~~~sh
python memory/exact_chain.py --compiler clang --output memory/results/exact_chain_certificate.json
~~~

The complete search visits 171,798,901 partitions, attaining its best score on 128 of them. Its minimum error is 54/192, or 9/32. Compare the generated JSON with `replication-results/exact_chain_certificate.json`, allowing the compiler identification and elapsed time to differ. The earlier compatibility certificate reports only a lower bound for two bits. The exhaustive search supplies the exact result. The December 9 rerun with Clang 19.1.0 reproduced the entire certificate except for elapsed time. The compatibility result matched as parsed JSON, and all eight search and witness tests passed.

## Offline reanalysis of recorded observations

From the extracted ZIP, run the following commands. They use Python's standard library and read observations that were already recorded.

~~~sh
python handoff_analysis.py --data replication-data --blocks
python repair_audit.py --data replication-data/repair-routing-input.json --import-checks replication-data/import-check.json.gz
~~~

The handoff program verifies the hashes of the November 18 timing journals and their counterbalanced schedule, trains on earlier blocks or other packages, and evaluates held-out costs. `--blocks` includes the 126 assignments. Compare its output with `replication-results/handoff-evaluation.json`. The bundled journals, completion receipts, freeze and source manifest retain their original bytes. `replication-data/PROTOCOL.md` describes the original timing study. The policy-selection analysis was formulated afterward.

The repair audit joins the grades and editor receipts to 138 archived import checks by replacement identity. Its output gives the results of accepting each recorded retry and of retaining the first patch after a failed import. The retry incurs its recorded editor cost in both cases. Compare the parsed JSON with `replication-results/repair-routing-audit.json`. For the leave-one-review-out calculation, the per-review disagreement count is the difference in calls between the broader and example-only rules. The denominator is the number of usable first patches in that review. Subtract each count from the corresponding total (7 disagreements, 46 proposals) to form its training estimate. From the repository root, the command below reconstructs the routing inputs from the original November records and uses the original import checks.

~~~sh
python paper/harness-design/repair_audit.py --import-checks experiments/dependency_memory/results/guard_feedback_2026-11-26/import-check.json.gz
~~~

The ZIP preserves the November protocol, selection method, first and final grades, corrected-example sensitivity and standalone panel timing under `replication-data/guard-feedback/`. In `final-grades.json.gz`, take usable rows whose first patch has `memory_pass` true and `panel_pass` false. Group their first-patch `behavior_sha256` values to obtain two patterns, appearing four and three times. In `replication-results.json`, the four new proposals on the corrected example yield three such disagreements. None of their twelve replacements has `private_pass` true. These four proposals form a separate sensitivity check on one review. The standalone `check-timing.json` records 8.3215 seconds for 1,488 executions across 51 distinct review/source pairs. The cost of authoring the fixtures remains unmeasured.

## Prospective studies

The recognition study would record whether the agent recommended asking a researcher and randomize asking or continuing within each recommendation group. Its primary comparison concerns the value of following that recommendation against asking randomly at the same rate. The article and companion describe the proposed field study and its grading. [Recognition design](recognition-study.tex) · [Field comparisons](field-evaluation.tex)

The separate repair trial described in `study-design.md` in the ZIP would compare a calibrated example-based rule with a fixed extra-probe rule on two model checkpoints. That document gives the proposed calibration and holdout allocation, costs and stopping rules. Both studies await prospective observations. Relative repository links in the archived protocols resolve from their original locations.

## Figures

Run these commands in the extracted ZIP with Matplotlib installed.

~~~sh
python retirement-bounds.py
python retry-outcomes.py
python design-frontier.py
python menu-geometry.py
python routing-figure.py
~~~

`retirement-bounds.py` computes the two endpoints from the error and skip probabilities with rational arithmetic, checks the values at 90%, 95% and 96%, and writes `retirement-bounds.pdf`. The other three mathematical figures illustrate the stated loss equations.

`retry-outcomes.py` draws `retry-outcomes.pdf` from seven archived first patches in one review that triggered only the broader check. Each patch has a recorded retry under each feedback condition. One of seven replacements passed all held-out inputs with failure-total feedback, one with change counts, and zero with change counts plus input names. Total editor times for the seven retries were 186.5, 203.5 and 198.5 seconds, respectively.

On December 9, the four exact calculations and both archive replays above reproduced the bundled results as parsed JSON. Both new figure programs reproduced their bundled PDFs byte for byte with Python 3.12.4 and Matplotlib 3.10.8.
