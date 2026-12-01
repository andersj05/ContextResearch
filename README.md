# ContextResearch

Research on repeated context compression when future task dependencies become
known gradually. We study which representations survive successive memory limits,
what information must be retained, and whether the mechanism helps real agents.

## Start here

For a visual introduction, open the [research overview](docs/research-overview.html):
the question, results, key decisions, searchable study library and next steps.
It is a self-contained HTML snapshot as of October 9, 2026.

1. [Current status](docs/STATUS.md): scientific checkpoint, open questions and next gates.
2. [Research map](docs/RESEARCH_MAP.md): choose the evidence relevant to your task.
3. [Experiment catalog](experiments/INDEX.md): summaries of every registered local
   study and diagnostic family, including negative results, interrupted runs and plans.
4. [Local experiment dashboard](experiments/dependency_memory/inspectable_repair/README.md):
   searchable study reports, paired math repair comparisons, and recorded model-output replay.
   Start with `./scripts/start_context_lab.ps1` from PowerShell.
5. [Working agent-tool list](docs/agent-tools.html): the ten implemented capabilities,
   CLI/MCP interfaces, readiness and limits; [setup guide](docs/AGENT_TOOLS_SETUP.md).

For the current controller assessment, see the
[November 8 findings report](docs/coding-tools-findings-2026-11-08.html).

For the October 23 grouped-repair result, run
`python scripts/export_grouped_repair_report.py --serve` and open the printed
localhost URL. This builds a plain-language report with the three-method token
comparison, step-by-step recorded replays, and all 20 jobs. The standalone
`build/grouped-repair-report/index.html` also opens directly in a browser.
Building or replaying the report makes no model calls.

For research agents, read [AGENTS.md](AGENTS.md), then the three entry points above.
Load the selected summary and its primary evidence before making a claim. The
171-paper inherited library is available for targeted retrieval, not required context.

## Current evidence

[Codebase model draft 0.5](research/CODEBASE_MODEL.md) reports a frozen
comparison of two command logs and targeted reruns. Across three held-out
upstreams the plain log was fastest overall at 52.934 seconds, and direct
execution won on toolz. An independent matcher reproduced every decision
in a 72-call online pilot. [Offline evidence](experiments/dependency_memory/results/handoff_reuse_2026-11-18/REPORT.md)
and [model evidence](experiments/dependency_memory/results/handoff_model_2026-11-18/REPORT.md)
give the comparisons and their scope.

The November 14 mathematical result is in [codebase model draft 0.4](research/CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md):
an exact restricted cost result for incomplete evidence probing and reliable
recovery, with classical sequential-testing attribution, adverse controls and
independent finite formulations. C83, living draft v0.50, records its scope;
there is no new extractor or agent-benefit result. The
[0.3 snapshot](research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md), tool contracts,
source walkthroughs and checked relational core retain their C82 scope.
The empirical checkpoint remains November 8, 2026, C80. The local
theory includes the exact four-bit chain optimum **9/32**, the full asymptotic
rate curve, finite coding constructions and an exact restricted
[codebase inspection experiment](research/CODEBASE_POLICY_FINDINGS_2026-11-06.md).
The [32-episode native source-bundle comparison](research/DECISION_TOOLS_FINDINGS_2026-11-07.md)
passes its selected-cohort quality gate: **15/16** trusted repairs versus **13/16**,
with 2.08% more reported tokens and 4.46% less agent time. All patches independently
replay. The two additional successes are TOMLKit tasks; broader replication and
the quality objective's separate contribution remain open. A later
[optional-tool comparison](research/NATIVE_TOOL_TRANSFER_FINDINGS_2026-11-08.md)
stops at 25 of 64 admissions with one unknown usage record and no helper calls
in its 19 helper-enabled runs. All 25 saved patches reconcile 52,686 case outcomes,
with one retained cleanup failure and one declared recheck. It establishes no
complete-cost or selector gain. Earlier comparisons stay frozen. **Improvement over deployed or native
compaction remains unestablished.** External proof and priority review also remain
open. See [status](docs/STATUS.md) for the current scope and the
[historical handoff](docs/history/STATUS_2026-10-02.md) for earlier milestones.

## Repository map

| Location | Purpose and entry point |
|---|---|
| [docs/](docs/README.md) | Current status, decisions, protocols and research workflow |
| [experiments/](experiments/README.md) | Study registry and categorized summaries |
| [experiments/dependency_memory/](experiments/dependency_memory/README.md) | Executable code, frozen contracts and saved results at stable paths |
| [research/](research/README.md) | Derivations, findings, source comparisons and dated audits |
| [paper/](paper/README.md) | Manuscript, living findings, authoritative claim register and bibliography |
| [sources/](sources/READING_GUIDE.md) | Focused readings and pinned implementation snapshots |
| [papers/](papers/), [paper-notes/](paper-notes/INDEX.md) | Inherited academic library and notes |
| [source-notes/](source-notes/INDEX.md), [synthesis/](synthesis/00-executive-map.md), [catalog/](catalog/sources.csv) | Inherited implementation notes, synthesis and source metadata |
| [provenance/](provenance/README.md) | Import records, source hashes and setup history |
| [compaction_frontier_v1/](compaction_frontier_v1/docs/README.md) | Historical supplied release; read its [evidence limitations](research/COMPACTION_FRONTIER_REVERSE_ENGINEERING.md) |
| [scripts/](scripts/README.md) | Index maintenance, validation and paper assembly |

See [where files belong](docs/REPOSITORY_STRUCTURE.md) before adding or moving files.
Use ignored `build/` for generated previews and `tmp/` for disposable work.

## Reproduce the completed work

Run from the repository root with Python 3.11+. These checks are offline and
require no model credentials, packages or GPU:

```powershell
python scripts/build_experiment_index.py --check
python -m unittest discover -s experiments/dependency_memory -t . -v
python scripts/validate_context_repo.py
python scripts/build_paper.py
```

The full scientific checks can take many minutes. The index check is fast and
does not run experiments. The paper builder writes ignored `build/paper/` previews.
For scoped checks and deliberate result regeneration, follow the selected study's
README and [research workflow](docs/RESEARCH_WORKFLOW.md). Frozen model launches
and historical collection scripts are not repository checks. Byte-identical
executed-workflow reproduction was recorded on Windows; portability is not established.

## Evidence and provenance

[paper/claims.csv](paper/claims.csv) governs substantive claims. The experiment
catalog routes to evidence; it does not replace raw results, protocols or claims.
Imported material retains its original IDs, hashes and review status. See the
[migration record](provenance/README.md) and [inherited corpus overview](HARNESS_CORPUS_README.md).
This remains the sole working repository; use `task/` for new branches.
