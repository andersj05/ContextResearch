# Inspectable repair lab

Small, readable tasks with exact graders and a local run-replay dashboard.
The new [math-v1 protocol](PROTOCOL_MATH.md) defines a harder, text-only ladder:
24 problems across lattice paths, modular counting, conditional probability
and rotational colorings. Core, Stretch and Challenge each contain eight tasks.
No model tools or code execution are part of these problems. The dashboard
shows a family-by-level accuracy table and a difficulty filter.

The current user-selected configuration is **GPT-5.6 Luna, low reasoning**,
using the existing subscription. See its [protocol](PROTOCOL_LUNA56.md) for
the information boundary and fixed budget. The original [GPT-5.5 protocol](PROTOCOL.md)
and stopped allocation remain preserved.

October 16: the [GPT-5.6 Luna low pilot](../results/inspectable_luna56_low_2026-10-16/README.md)
completed 24 tasks and 30 model calls: 21 initial successes, three eligible
mistakes, keep 3/3 and remove 2/3. These real answers are replayable in the UI.
The earlier [GPT-5.5 attempt](../results/inspectable_gpt55_2026-10-16/README.md)
stopped with one unknown. The [synthetic walkthrough](../results/inspectable_fixture_2026-10-16/README.md)
is separately labeled and makes no model calls.

To open existing results, run `./scripts/start_context_lab.ps1` from PowerShell,
then visit `http://127.0.0.1:8765`. Leave the terminal open while using the app.
There are no npm packages, build step, credentials or network services to install.

Commands for a **new**, separately allocated run from the repository root
(use a new output directory; completed or stopped allocations are sealed):

```powershell
python -m experiments.dependency_memory.inspectable_repair preflight --output tmp/inspectable-new-preflight.json
python -m experiments.dependency_memory.inspectable_repair prepare --suite math-v1 --output experiments/dependency_memory/results/inspectable_new_allocation --preflight tmp/inspectable-new-preflight.json
python -m experiments.dependency_memory.inspectable_repair run --run experiments/dependency_memory/results/inspectable_new_allocation
python -m experiments.dependency_memory.inspectable_repair verify --run experiments/dependency_memory/results/inspectable_new_allocation
python -m experiments.dependency_memory.inspectable_repair.math_audit --run experiments/dependency_memory/results/inspectable_new_allocation --output tmp/math-independent-audit.json
python -m experiments.dependency_memory.inspectable_repair serve
```

The dashboard listens on localhost only. Open the URL printed by `serve`.
Recorded replay makes no model calls. Existing frozen study reports are listed
in the study library; new inspectable runs support full step-by-step replay.
The model's short explanation is self-reported and is not private reasoning.

The [larger 120-task math batch](../inspectable_math_batch/README.md) has its own
frozen generator and four-worker runner. Its dashboard overview compares keep
and remove on the same eligible failures, with paired wins/ties, exact-test
context and missing-outcome bounds. The earlier pilot stays separate. All
responses remain available through the existing task replay and input inspector.

The October 16 math pilot has an [original phase](../results/inspectable_math_v1_2026-10-16/README.md)
and a [continuation/report](../results/inspectable_math_v1_continuation_2026-10-16/README.md).
An account-read interruption is preserved as unknown; only never-admitted
tasks enter the separately frozen continuation. Both phases are selectable in
the dashboard. The combined report accounts for all 24 planned tasks, including
the missing answer. `math_report` verifies their disjoint identities and
unchanged task content before combining results; it makes no model calls.

`prepare --fixture` creates a clearly labeled deterministic software fixture.
Add `--suite math-v1` for the new ladder; the default `repair-v1` remains the
original three-family suite. Old manifests without a suite tag retain that
original interpretation. The math allocation always has six tasks per family;
it cannot silently shrink or expand a difficulty cell.
Fixture runs do not need sign-in or make network requests. Live runs use the
existing Codex subscription and refuse fallback or an already started run.
No API keys are needed. Raw account/credential data are never saved.

The dashboard lists `inspectable_*` run directories under the stable results
folder. Its study library reads the whole experiment registry and the original
registered reports/protocols. Historical studies are report views; full replay
currently supports the new inspectable format only. The dashboard is read-only:
it never launches, resumes, deletes or edits experiments. Export downloads a
portable JSON view of the selected run. Refresh reloads saved disk results.

Focused offline checks:

```powershell
python -m unittest experiments.dependency_memory.inspectable_repair.test_math experiments.dependency_memory.inspectable_repair.test_lab experiments.dependency_memory.inspectable_repair.test_server -v
```

For the complete repository suite, both import roots are needed by its older
flat modules and newer packages. Use a fresh validation output directory:

```powershell
$env:PYTHONPATH = "$PWD;$PWD/experiments/dependency_memory"
python scripts/run_offline_tests_parallel.py --top-level-directory . --output tmp/context-lab-validation --workers 8
```
