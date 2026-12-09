# Reproducing the paper

Upload the source ZIP to Overleaf and set `main.tex` as the main document, or extract it locally and run `tectonic main.tex`. With pdfLaTeX, run `pdflatex main.tex` until the cross-references settle. The ZIP includes the vector figures and the official `neurips_2026.sty` file, used in preprint mode. The article can be typeset without running Python. [Template distributed by NeurIPS](https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip)

The technical companion contains the detailed proofs, experimental protocols, archive calculations and proof index. To build it from the same ZIP, select `technical-supplement.tex` as the Overleaf main document or run `tectonic technical-supplement.tex` locally. Keep the article PDF as `harness-design.pdf` alongside `technical-supplement.pdf` so each document’s link to the other opens the right file. Each builds independently. [Technical companion source](technical-supplement.tex) · [Technical companion PDF in the repository](../../output/pdf/technical-supplement.pdf)

The one-page routing note *What is a better first choice worth?* works through a two-route example. At 72% first-choice accuracy the model finishes more jobs than the fixed rule, but its fee still raises operating cost. To typeset it from the same ZIP, select `routing-supplement.tex` as the Overleaf main document or run `tectonic routing-supplement.tex` locally. Keep the resulting `routing-supplement.pdf` beside the technical companion for the link in its reproducibility appendix. [Routing source](routing-supplement.tex) · [Routing PDF in the repository](../../output/pdf/routing-supplement.pdf)

To rebuild the ZIP from a repository checkout, run `python scripts/package_harness_paper.py` from the repository root. It reads the manuscript, checkers, protocol, proof sources and recorded data and writes `output/overleaf/harness-design.zip`. OpenAI Codex assisted with drafting and revising the manuscript and running the documented checks.

## Exact calculations

The [proof table](references.tex) maps seventeen distinct numbered results across the two documents. The article states six. The technical companion proves sixteen, including five also stated in the article. Their numbers begin with S in the companion. Article Appendix A proves the loss identity along visited histories. Appendix B gives the stability, missing-outcome and paired-inference certificates. The one-block memory calculation in the article has a separate exhaustive certificate. [Visited histories](policy-certificate.tex) · [Evidence certificates](decision-certificates.tex) · [Memory handoff](memory-handoff.tex)

Fifteen distinct results have Lean formalizations. The workload purchase and missing-outcome propositions have written proofs and exact checks on finite examples. In the `lean` directory, run `python check.py` after fetching the [pinned dependencies](lean/README.md). The December 9 build with Lean 4.24.0 passed. The audit followed the dependencies of 508 theorem declarations across 29 proof modules, including declarations generated during elaboration. It found three axioms, `propext`, `Quot.sound` and `Classical.choice`.

For the optional-review result, `sharp_extremes` verifies both ways of allocating a fixed mass of errors to strata in order of repair value. `attain_between` proves that every intermediate value is attainable, and `retire_check_iff` characterizes a strict saving for every allocation. The paper constructs a joint law for draft grades and check outcomes from each allocation. With perfect review at 0.10 loss units, a unit loss per missed error, no decision overhead and half the reviews skipped, optional review saves five units in fees per hundred jobs. At 90% first-pass accuracy its net saving ranges from −5 to +5. At 95% the worst case breaks even. At 96% the net range is +1 to +5, with four additional errors per hundred in the worst case. [Proof and assumptions](capability.tex) · [Lean declarations](lean/Harness/CheckRetirement.lean)

The extension to several model releases has a written backward-induction proof. It assumes known workloads and one installation choice at the start of each period. For each candidate installation, add the migration bill, the operating cost for that period and the remaining cost starting from that installation. Take the minimum, working back from zero after the last period. If a team can reuse previously purchased modules, its state must include those purchases. [Switching across releases](design-method.tex)

The rule for buying early advice follows from the expert-timing and installation results. The shared-attention recursion is a second written application of backward induction. Spending the one slot on today’s brief saves 0.01. Saving it for tomorrow permits four choices. Their expected savings are 0 for never asking early, −0.01 for asking only with one investigator, +0.015 for asking only with two, and +0.005 for asking with either. These values average the two equally likely staffing levels. Randomizing averages the five policy values, so the best possible saving is 0.015. [Derivation and assumptions](expert.tex)

Run the following in the extracted source bundle with Python 3.11 or later.

~~~sh
python design_checks.py
python check_certificates.py
python check_workload.py
python measurement_checks.py
~~~

The design program enumerates four immediate actions, sixteen test-contingent plans, and four installations. It compares the exact costs across all breakpoints and intervening regions and reports per-job losses and total installation costs. Its output is recorded in `replication-results/design-optimum.json` in the ZIP.

The certificate program uses rational arithmetic. In the diagnostic example, it reconstructs the prior and the three signals, enumerates admissible choices and posterior splits, and checks matching lower affine bounds. The theorem keeps the menus and statewise plan losses fixed when comparing signals. The program also computes the risks of early and late assignments by summing over possible source answers, including the observable fallback in the execution example. Its JSON output is recorded in `replication-results/exact-certificates.json` in the ZIP. [Diagnostic comparison](information-and-choice.tex)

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

`study-design.md` in the ZIP describes the proposed cross-model repair trial, including its estimands, allocation, costs and stopping rules. Recruitment and prospective measurements remain pending. Repository links in the included study documents resolve from their original locations.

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
