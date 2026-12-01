# Working agent-tool list

Updated 2026-11-26. Implemented codebase tools in this repository, not every built-in tool available in the host agent.

This is generated from [agent_tools.json](agent_tools.json). Update that catalog, then run
`python scripts/build_agent_tools.py`; `--check` checks freshness and implementation links.

We have **10 current capabilities**. The project setup exposes **3 MCP tools**:
`code_map`, `code_read`, `code_state`. The other 7 are available through CLI commands
using the agent's ordinary shell. Implemented does not mean proven useful in normal coding.

[HTML view](agent-tools.html) · [Setup and usage](AGENT_TOOLS_SETUP.md) ·
[Honest findings report](coding-tools-findings-2026-11-08.html)

| Tool | Question | Agent interface |
|---|---|---|
| [Repository map](#map) | Where should I start looking? | `code_map` + CLI |
| [Context reader / source bundle](#read) | What code and supporting evidence should I read? | `code_read` + CLI |
| [Impact tracer](#impact) | What calls or references this code, and what does it depend on? | CLI |
| [Test finder](#tests) | Which existing tests are likely to exercise this code? | CLI |
| [Change batch planner](#batch) | Which requested edits need coordination and can share context? | CLI |
| [Shared-state inspector](#state) | Which methods touch the same instance fields without calling one another? | `code_state` + CLI |
| [Decision-sensitive probe planner](#probes) | Which observation is worth making before choosing a repair? | CLI |
| [Regression witness checker](#witness) | Does this test actually detect the original bug? | CLI |
| [Conditional repair-site checker](#repair-site) | Can changing this one decision satisfy the supplied examples? | CLI |
| [Retry decision auditor](#retry-gate) | Would this checker send a valid answer back or accept a known defect? | CLI |

The underlying source-selection modes (`reader`, `cost`, `bundle`) are policies of
the reader, not extra tools. `full_only` is a CLI escape policy; it is not an MCP server mode.
The ordinary-use setup fixes `bundle` at startup and enables the separate shared-state view.
Frozen experiment profiles keep their own declared menus, state access and source roots.

<a id="map"></a>

## Repository map

Ranks Python definitions by lexical matches in names, paths, docstrings and bodies; returns exact symbol identifiers and snapshot hashes.

**Availability:** Implemented; CLI and MCP interface checks exist.

**Evidence:** No isolated practical-gain result for mapping. The November 16 required-use smoke passes. In the completed 64-run optional-MCP pilot, one of 48 helper-enabled identities uses the helper (two maps and two full reader calls). The joint primary continuation gate fails.

**Limit:** Python only. Lexical ranking and a bounded index can miss relevant code; follow pagination and inspect skipped-file limits.

**Behavior:** Reads and parses source; does not import or execute the target repository.

```powershell
python scripts/decision_context.py --root ROOT map --query "behavior or symbol"
```

[Guide](../experiments/dependency_memory/code_navigation/README.md) · [Implementation](../experiments/dependency_memory/code_navigation/nav.py)

<a id="read"></a>

## Context reader / source bundle

Keeps requested definitions complete when they fit and chooses supporting callers, callees and public tests using bounded source views.

**Availability:** Implemented; bundle is the ordinary-use setup policy. Reader and cost-only policies remain comparison options.

**Evidence:** Earlier prescribed-use candidate: 15/16 versus reader 13/16 with 2.08% more tokens. The completed November 16 optional-MCP pilot has bundle 14/16, native 12/16, reader 12/16 and cost 13/16. Bundle uses 6.508% more tokens and 6.774% more time than native; gains over native occur in one repository. Joint primary and selector-use gates fail: no bundle identity calls the helper. No practical selector gain is established.

**Limit:** Hand-set repair-evidence proxy; static dependencies are incomplete. An 80-state beam is not a global optimum. Follow explicit fallback/continuation markers.

**Behavior:** Reads source only. CLI is normally stateless; MCP retains helper-returned ranges in process memory, not agent knowledge.

```powershell
python scripts/decision_context.py --root ROOT --mode bundle read SYMBOL --question "behavior being repaired" --detail full
```

[Guide](../experiments/dependency_memory/decision_tools/README.md) · [Implementation](../experiments/dependency_memory/decision_tools/bundle.py)

<a id="impact"></a>

## Impact tracer

Returns incoming and outgoing static candidate relationships, including useful import and same-class references.

**Availability:** Implemented CLI prototype with offline checks and demonstrations.

**Evidence:** No measured agent efficacy for this individual tool.

**Limit:** Dynamic dispatch, aliases and runtime reachability may be unresolved. Missing links are not proof of independence.

**Behavior:** Parses source without executing it.

```powershell
python scripts/code_nav.py --root ROOT impact SYMBOL
```

[Guide](../experiments/dependency_memory/code_navigation/README.md) · [Implementation](../experiments/dependency_memory/code_navigation/nav.py)

<a id="tests"></a>

## Test finder

Suggests existing tests using static reference paths and separately labeled text matches.

**Availability:** Implemented CLI prototype with offline checks and demonstrations.

**Evidence:** No measured agent efficacy for this individual tool.

**Limit:** Suggested test identifiers are not verified pytest collection or runtime coverage. Confirm them and retain the ordinary regression suite.

**Behavior:** Does not collect or execute tests.

```powershell
python scripts/code_nav.py --root ROOT tests SYMBOL
```

[Guide](../experiments/dependency_memory/code_navigation/README.md) · [Implementation](../experiments/dependency_memory/code_navigation/nav.py)

<a id="batch"></a>

## Change batch planner

Groups requested symbols using known graph connections and source overlap.

**Availability:** Implemented CLI prototype with offline checks and demonstrations.

**Evidence:** Grouping and overlap are engineering outputs, not measured token savings.

**Limit:** Advisory groups only; not a scheduler, safe-parallelism proof or complete dependency analysis.

**Behavior:** Does not edit code or dispatch agents.

```powershell
python scripts/code_nav.py --root ROOT batch SYMBOL_A SYMBOL_B
```

[Guide](../experiments/dependency_memory/code_navigation/README.md) · [Implementation](../experiments/dependency_memory/code_navigation/nav.py)

<a id="state"></a>

## Shared-state inspector

Finds same-class methods with direct references to shared fields, with literal access lines and method identifiers for follow-up reads.

**Availability:** Implemented CLI and optional MCP tool; enabled in this ordinary-use setup.

**Evidence:** Authored checks and retrospective source inspection exist. No native repair benefit measured.

**Limit:** Syntactic analysis within one lexical class. Does not establish writes, aliases, inheritance, concurrency or complete side effects.

**Behavior:** Reads source only. This separate tool is not part of the earlier frozen efficacy comparisons.

```powershell
python scripts/inspect_shared_state.py --root ROOT SYMBOL
```

[Guide](../experiments/dependency_memory/shared_state/README.md) · [Implementation](../experiments/dependency_memory/shared_state/inspect.py)

<a id="probes"></a>

## Decision-sensitive probe planner

Minimizes expected decision loss plus observation cost under supplied hypotheses, priors, repair losses and deterministic predicted outcomes. Reports entropy separately.

**Availability:** Implemented finite-model solver; exact within its declared model, horizon and limits.

**Evidence:** Independent finite checks and authored native interface exposure; no practical coding efficacy result.

**Limit:** Does not infer or calibrate priors, outcomes or repair costs. Model-building work and actual observations must also be charged.

**Behavior:** Reads JSON and computes a plan; executes zero probes and calls no model.

```powershell
python scripts/plan_code_probes.py MODEL.json --depth 2
```

[Guide](../experiments/dependency_memory/decision_tools/README.md) · [Implementation](../experiments/dependency_memory/decision_tools/probes.py)

<a id="witness"></a>

## Regression witness checker

Runs identical selected tests on isolated original and repaired source copies, comparing named case outcomes and retaining logs.

**Availability:** Implemented raw-Git-source CLI. Requires Git and a target-compatible Python runtime with pytest and project dependencies.

**Evidence:** 21 raw-source checks and a 32-identity retrospective diagnostic; native usefulness remains unmeasured. The companion unittest recorder preserved nested backend and class outcomes on five pathspec snapshots. Its usage and primary execution records are linked in the guide.

**Limit:** A failure-to-pass witness can accompany an incorrect repair. Does not replace trusted grading or broader validation.

**Behavior:** Executes supplied tests in two copies and writes result artifacts. Does not reset, commit or edit the original working tree.

```powershell
python scripts/check_regression_witness_raw.py --root ROOT --base BASE_COMMIT --source src/package --module package --python TEST_PYTHON -- tests/test_regression.py -q
```

[Guide](../experiments/dependency_memory/repair_witness/README.md) · [Implementation](../experiments/dependency_memory/repair_witness/raw_witness.py)

<a id="repair-site"></a>

## Conditional repair-site checker

Traces a Python condition and tests both Boolean actions on full examples. Returns a concrete veto or an inconclusive result.

**Availability:** Local CLI for small trusted deterministic Python functions and JSON examples.

**Evidence:** On 14 challenge programs coverage and forcing excluded 32 mutations. It flagged zero of 16 unrestricted first proposals.

**Limit:** A veto applies only to the declared pure single-branch edit. Re-entry and unsupported observations weaken the check.

**Behavior:** Executes supplied functions locally under a line budget and prints evidence as JSON.

```powershell
python scripts/check_repair_site.py SOURCE.py --function NAME --line LINE --examples EXAMPLES.json --scope any
```

[Guide](../experiments/dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md) · [Implementation](../experiments/dependency_memory/repair_feasibility/probe.py)

<a id="retry-gate"></a>

## Retry decision auditor

Calls a trusted acceptance function on independently labeled control outputs. Separately counts unnecessary retries, accepted defects and undecided checks.

**Availability:** Local CLI with two example checkers and nine labeled controls in the study.

**Evidence:** The property checker accepted all four valid controls and rejected all five defective controls. Two real extra model calls were measured in the two-task routing experiment.

**Limit:** Coverage depends on the controls and the correctness of their labels. Corpus prevalence requires representative sampling.

**Behavior:** Imports and executes the supplied local checker. Prints per-control decisions and returns a failing exit code for a discrepancy.

```powershell
python scripts/audit_retry_gate.py CONTROLS.json --checker my_project.verification:accepts
```

[Guide](../experiments/dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md) · [Implementation](../scripts/audit_retry_gate.py)

## Historical entry points

These remain available for reproduction; setup does not register them as extra MCP tools.

| Entry point | Role |
|---|---|
| [Original five-tool context reader](../scripts/code_nav.py) | The context subcommand remains available. The current setup uses the later source-bundle reader instead. |
| [Whole-definition controller](../scripts/context_reader.py) | Reader, batch and adaptive policies are retained for reproduction of C77. |
| [Fine-view v2 controller](../scripts/quality_context_reader.py) | Retained for C78; full detail bypasses its optimizer. Do not substitute it for the current bundle. |
| [Earlier compact-context helper](../experiments/dependency_memory/codex_workflow/context_tool.py) | Historical workflow helper; not registered by this setup. |
| [Original archive-based witness](../scripts/check_regression_witness.py) | Preserved historical implementation. Use the raw-source continuation for new development checks. |

## Maintenance

When a tool is added, renamed, exposed through another interface, retired or newly evaluated,
update the canonical catalog in the same change and regenerate both views. Link a primary
finding before upgrading an efficacy claim. Local installation/connection checks belong in
ignored `build/agent-tools/`; they are not new model-study evidence.
