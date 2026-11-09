# Project guidance

| Need | Read |
|---|---|
| A visual overview of the research so far | [Research overview (HTML)](research-overview.html) |
| An honest assessment of the coding-tool controller and workflow gains | [Coding-tools findings (HTML, November 8)](coding-tools-findings-2026-11-08.html) |
| Which tools agents can actually use | [Working tool list](AGENT_TOOLS.md), [HTML catalog](agent-tools.html), [local setup](AGENT_TOOLS_SETUP.md) |
| Current checkpoint and next work | [Status](STATUS.md) |
| Choose evidence for a research task | [Research map](RESEARCH_MAP.md) |
| Find experiment outcomes | [Experiment catalog](../experiments/INDEX.md) |
| Decide where a file belongs | [Repository structure](REPOSITORY_STRUCTURE.md) |
| Add sources, write or validate | [Research workflow](RESEARCH_WORKFLOW.md) |
| Understand a research choice | [Decision record](DECISIONS.md) |
| Review the rollback experiment design | [October 8 review handoff](ROLLBACK_REVIEW_HANDOFF_2026-10-08.md) |
| Inspect an older handoff | [History index](history/README.md), [October 2 closeout](END_OF_DAY_2026-10-02.md) |

The [HTML overview](research-overview.html) is an offline, self-contained snapshot.
Its study library is generated from the registry with
`python scripts/build_research_overview.py`; use `--check` to check freshness and
evidence links without writing. The dated narrative lives in
[the HTML template](../scripts/templates/research_overview.html) and needs review
when research conclusions change. This builder does not run experiments.

The dated [coding-tools report](coding-tools-findings-2026-11-08.html) separates
the prescribed-use result against our custom reader from the incomplete test
against ordinary coding tools. Rebuild its saved-result tables with
`python scripts/build_coding_tools_findings.py`; `--check` verifies freshness,
evidence links and the saved gate bindings without running experiments.

## Shared experiment design

- [Experiment protocol](EXPERIMENT_PROTOCOL.md): information channels, timing,
  controls, cost and claim boundaries. Its early milestone paragraphs are dated history.
- [Feedback research protocol](FEEDBACK_RESEARCH_PROTOCOL.md): prospective design
  requirements; incomplete launch fields remain incomplete.
- [Staged pilot specification](LLM_PILOT_SPEC.md) and [held-out renderers](HELDOUT_RENDERERS.md):
  distinguish implemented offline checks from unfinished evaluations.

## Historical contracts and implementation notes

These are linked from their [study summaries](../experiments/INDEX.md). They record
past scopes and allocations; reading them does not authorize new dispatches.

- [Development pilot](DEVELOPMENT_PILOT.md) and [first Luna launch](LUNA_DEVELOPMENT_RUN.md).
- [Revision diagnostic](REVISION_DIAGNOSTIC.md).
- [Transfer study](TRANSFER_STUDY.md) and [separate continuation](TRANSFER_CONTINUATION.md).
- [Luna 6 prompt follow-up](LUNA6_DATA_FIRST_FOLLOWUP.md).

Later frozen protocols live beside their implementation under
[experiments/dependency_memory/](../experiments/dependency_memory/). Keep those
original locations; use the catalog to reach the correct version.
