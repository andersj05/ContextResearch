# Repository tools

For the [working agent-tool list](../docs/AGENT_TOOLS.md), edit
`docs/agent_tools.json` and run `python scripts/build_agent_tools.py`.
`--check` verifies its generated Markdown/HTML views and implementation links.
`python scripts/setup_agent_tools.py --prepare` checks a project-local MCP
candidate; `--install` registers the three source tools and `--check` verifies
the installed connection. See the [setup guide](../docs/AGENT_TOOLS_SETUP.md).

Run from the repository root. Most research work needs only these entry points:

| Command | Purpose | Writes |
|---|---|---|
| `python scripts/build_experiment_index.py --check` | Fast catalog paths, coverage and freshness check | Nothing |
| `python scripts/build_experiment_index.py` | Rebuild views from the editable registry | Experiment index and categorized summaries |
| `python scripts/validate_context_repo.py --navigation-only` | Fast Markdown links, citations, claims and catalog checks | Nothing |
| `python scripts/validate_context_repo.py` | Full offline evidence validation and deterministic regeneration in memory | Nothing |
| `python scripts/build_paper.py` | Assemble the manuscript and check citations | Ignored `build/paper/` previews |
| `python scripts/run_offline_tests_parallel.py --workers 8 --top-level-directory . --output tmp/offline-tests` | Run every discovered unittest once across isolated module processes; verify exact test-ID coverage | New per-module logs, manifest and summary; choose an unused output directory |
| `python scripts/inspect_rollback_information.py` | Reinspect saved v6/v7 request boundaries and descriptive recovery endpoints, without model calls | Nothing unless an unused `--output` path is supplied |
| `python scripts/export_grouped_repair_report.py --serve` | Build and preview the October 23 plain-language report; compare three methods and replay all 20 jobs from saved records | Ignored `build/grouped-repair-report/index.html`; a read-only localhost preview |
| `python scripts/export_codex_workflow_report.py --serve` | Show the November 5 native Codex pilot, actual patches, correctness, timing and usage | Ignored preview under `build/codex-workflow/grading/review-report/`; localhost port 8768 |
| `python scripts/audit_codex_workflow.py` | Reconstruct the pilot patches and replay the pinned upstream tests without model calls | Saved audit and test-replay records in the pilot result directory |

The full scientific test command is
`python -m unittest discover -s experiments/dependency_memory -t . -v`.
The explicit repository import root supports packages with cross-study imports.
The parallel runner is an alternative for the same discovered suite, with
separate temporary directories and explicit outcomes for every allocated test.
Its successful exit requires both complete coverage and passing results;
environment-dependent skips remain visible. For isolated child imports,
include both the checkout root and `experiments/dependency_memory` in the
process `PYTHONPATH`: this repository mixes qualified package imports and
older flat imports. Parent discovery alone can hide a missing child import
root. Preserve any initial errors and record an exact-ID continuation rather
than overwriting the first run.
Use a selected [study summary](../experiments/INDEX.md) and its implementation
README for scoped scientific commands. Result generators can overwrite their
named outputs; choose them deliberately.

Other scripts here analyze saved Luna/transfer evidence, prepare particular
historical launches, or maintain the inherited source corpus. They are not an
instruction to run every script. In particular, `fetch-papers.ps1`,
`fetch-arxiv-metadata.py` and historical collection/recovery utilities can require
network services or original inputs. The inherited `validate-repository.py`
writes a historical broad-corpus report and is not the default validator.

The five Python navigation prototypes run through `python scripts/code_nav.py --root PATH map --query NAME`; see the [tool guide](../experiments/dependency_memory/code_navigation/README.md). `scripts/build_code_navigation_showcase.py` uses the bundled document Python runtime to build the PDF showcase and portable toolkit under ignored `build/code-navigation/`.

The exact finite policy experiment is replayed with `python -m experiments.dependency_memory.codebase_policy.run --check`. `scripts/demo_codebase_policy.py` runs its policy against fresh source-reader calls on an authored checkout. See the [findings](../research/CODEBASE_POLICY_FINDINGS_2026-11-06.md). `scripts/export_codebase_policy_report.py` uses the bundled PDF runtime to build the four-page report under ignored `build/codebase-policy/`.

The practical source controller runs through
`python scripts/context_reader.py read SYMBOL --root PATH --mode reader --question TEXT`.
Use `--mode adaptive` or `--mode batch` to inspect the alternative policies.
The adapter accepts global options before or after the subcommand. See the
[tool guide](../experiments/dependency_memory/context_controller/README.md) and
[fresh-task findings](../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md).
`audit_context_controller.py --replay` independently checks saved production
changes and trusted test outcomes; `replay_controller_choices.py` reproduces
initial helper packets and compares menus without model calls;
`summarize_controller_mechanisms.py --check` checks the saved descriptive counts.
`export_context_controller_report.py` uses the bundled PDF runtime to create the
findings document under ignored `build/context-controller/`.

The separate fine-view prototype runs through
`python scripts/quality_context_reader.py read SYMBOL --root PATH --question TEXT`.
Use `--mode reader` for the unchanged default reader and `--detail full` for
explicit source expansion. See its [model and protocol](../experiments/dependency_memory/context_controller_v2/README.md).
Full requests bypass the revised optimizer. The default `auto` detail is needed
to exercise its quality-aware view selection; full requests still obey the byte cap.
`audit_context_controller_v2.py --replay` checks accounting, declared range state
and trusted patch outcomes; `replay_controller_v2_choices.py` compares fixed
initial requests offline using the recorded actor Python version. Neither script
launches model episodes.

`diagnose_controller_v2_auto_views.py` is a separate post hoc diagnostic that
changes reconstructed requests to automatic detail. Its source selections are
not observed coding outcomes. `check_controller_v2_message_sensitivity.py`
regrades the timestamp task with an explicitly declared alternative message
contract, leaving all primary scores unchanged. Both require primary collection
to finish. `summarize_controller_v2_mechanisms.py --check` verifies saved behavior
counts; `export_context_controller_v2_report.py` builds the audited PDF in
ignored `build/context-controller-v2/`.

`resume_context_controller_v2.py` is bound by the runtime amendment: it preserves
the nine original admissions and installs the verified Windows multiprocessing
main guard only in the 23 unstarted identities. Its `verify` action uses local
sandbox commands with no model calls. Its `collect` action is limited to the
existing allocation and never repeats an admitted identity.

After all primary terminal records exist, `replay_context_controller_v2_patches.py`
can run the independent trusted suites with two local workers. It cannot overlap
the model collection, saves an input-bound replay plan and never overwrites
individual replay results. The accounting auditor subsequently checks exact case
outcomes. A known accounting gap still produces a failed overall accounting
audit even when source integrity and patch replay pass.

The new development adapters are `decision_context.py` for full root source
with selected supporting evidence and `plan_code_probes.py` for explicit
hypothesis/loss-based diagnostic planning. See the
[decision-tool guide](../experiments/dependency_memory/decision_tools/README.md).
Neither tool calls a model or establishes a practical gain by itself.
