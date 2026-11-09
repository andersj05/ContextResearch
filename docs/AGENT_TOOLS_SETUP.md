# Agent tools: local setup and use

The [working list](AGENT_TOOLS.md) and [HTML catalog](agent-tools.html) describe
eight implemented capabilities. Three are available from the existing MCP
server; five are CLI-only. All CLI entry points already live in `scripts/`.
This is ordinary development setup, not a new experiment allocation.

## Project-local MCP setup

The installer exposes `code_map`, `code_read` and `code_state` under the server
name `contextresearch_sources`. It fixes the source root at startup, uses the
`bundle` reading policy, enables the separate shared-state view and uses the
qualified blocking stdio transport. It copies the unchanged implementation into
a versioned directory under ignored `build/agent-tools/` and checks its hashes.

From this checkout on Windows, using the existing dedicated MCP runtime:

```powershell
python scripts/setup_agent_tools.py --prepare
python scripts/setup_agent_tools.py --install
python scripts/setup_agent_tools.py --check
codex mcp get contextresearch_sources --json
```

`--prepare` creates and checks an inspectable candidate in
`build/agent-tools/config.candidate.toml`. `--install` writes one managed entry in
the target project's `.codex/config.toml`. It preserves unrelated settings and
refuses an existing unmanaged entry with the same name. `--check` performs local
initialization, discovery and a source-map call. These operations make no model
calls and launch no study. Machine-specific configuration and copied runtimes
stay ignored by Git; this script and the catalog are what we share.

For a new machine, create a separate runtime with the existing pinned requirement:

```powershell
py -3.12 -m venv build/navigation-mcp-runtime
build/navigation-mcp-runtime/Scripts/python.exe -m pip install -r experiments/dependency_memory/navigation_mcp/requirements.txt
python scripts/setup_agent_tools.py --install
```

Use `--python PATH` for another interpreter containing `mcp==1.26.0`, and
`--root PATH` to prepare the integration for another target checkout. On Linux
or macOS, pass the virtual environment's `bin/python` path explicitly. Successful
checks on this Windows setup do not establish all-platform compatibility.

Codex loads project configuration only for trusted projects. The documented
configuration supports local stdio commands, arguments and working directories.
See the [official configuration guide](https://learn.chatgpt.com/docs/config-file/config-basic)
and [MCP guide](https://learn.chatgpt.com/docs/extend/mcp?surface=cli), checked
November 8, 2026. Registration, local connectivity and model use are separate:
a currently open chat may need its tools reloaded before the new names appear.
No local setup check demonstrates adoption or coding benefit.

## How an agent should use the tools

1. Use `code_map` with the behavior or symbol name. Copy an exact returned ID.
2. Use `code_read` with `targets: [ID]` and a concrete `question`. Full requested
   definitions still allow supporting-source selection. Read continuation and gap labels.
3. Use `code_state` for a class method when a mutator, renderer or serializer may
   share fields without a direct call. Follow related IDs with `code_read`.
4. Use the CLI impact, tests and batch commands when those specific questions arise.
5. Use the probe planner only after supplying a decision model. Use the witness
   checker to assess a particular regression test, then retain broader validation.

Example MCP arguments (replace the ID with one returned from the map):

```json
{"query": "parse", "max_bytes": 12000}
```

```json
{"targets": ["src/parser.py:Parser.parse@40"], "question": "Which state must be preserved after a failed parse?", "detail": "full", "max_bytes": 12000}
```

```json
{"target": "src/parser.py:Parser.parse@40", "max_bytes": 12000}
```

The default index is bounded to 2,000 Python files, 2 MB per file and 50 MB total.
This research repository contains many archived examples, so inspect
`index.limit_hit`, skipped files and pagination. An empty search is not proof
that a symbol is absent. Use ordinary search or a narrower task checkout when
the index is incomplete. These tools supplement ordinary file reading and tests.
Static tools never import target source. Index/root restrictions are not an OS sandbox.

The MCP server remembers only ranges returned by its own reads, with file-hash
invalidation; normal CLI use is stateless. That difference must be declared in
an experiment. `code_state` is an extra development tool, not part of C79/C80.

## CLI examples with no model calls

The first five commands use the supplied authored shop example:

```powershell
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example map --query total
python scripts/decision_context.py --root experiments/dependency_memory/code_navigation/example read total --question "quantity validation and tax" --detail full
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example impact total
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example tests total
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example batch total checkout preview
python scripts/plan_code_probes.py experiments/dependency_memory/decision_tools/examples/complementary_contracts.json --depth 2
```

Shared-state analysis needs a real class method; replace the placeholders:

```powershell
python scripts/inspect_shared_state.py --root ROOT "path.py:Class.method"
```

The witness checker needs an explicit base commit, all production source roots
and import modules, and a test runtime with pytest and the target dependencies:

```powershell
python scripts/check_regression_witness_raw.py --root ROOT --base BASE_COMMIT --source src/package --module package --python TEST_PYTHON -- tests/test_regression.py -q
```

It executes tests in two copies and retains results. It does not reset the working
tree. The local `build/codex-workflow/venv312/Scripts/python.exe` contains pytest
8.4.2 and can run the authored witness checks; it is not automatically the correct
runtime for arbitrary repositories. The MCP runtime does not include pytest.

## Maintenance and experiment boundaries

Edit [agent_tools.json](agent_tools.json), then regenerate both views:

```powershell
python scripts/build_agent_tools.py
python scripts/build_agent_tools.py --check
python -m unittest scripts.test_setup_agent_tools -v
python scripts/validate_context_repo.py --navigation-only
```

Do not change frozen source policies or saved evidence to make setup pass. Future
model experiments must explicitly disable this inherited development server or
include it in their frozen information-access contract. A server rooted at this
research checkout must not silently give an evaluation actor access to evaluator
files or other tasks. Existing closed studies remain closed; preparation and
local tool checks do not launch their pending model allocations.

The [findings report](coding-tools-findings-2026-11-08.html) remains the evidence
summary. None of this registration work establishes a practical gain over
ordinary coding tools.
