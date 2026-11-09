#!/usr/bin/env python3
"""Generate the working agent-tool list as Markdown and standalone HTML; no model calls."""
from __future__ import annotations

import argparse
import ast
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs/agent_tools.json"
MARKDOWN = ROOT / "docs/AGENT_TOOLS.md"
HTML = ROOT / "docs/agent-tools.html"


def read_catalog() -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    ids = [row["id"] for row in data["tools"]]
    if len(ids) != len(set(ids)) or data["schema_version"] != 1:
        raise ValueError("Invalid schema or duplicate tool IDs")
    for row in data["tools"] + data["historical"]:
        for field in ("guide", "implementation", "entrypoint"):
            if field in row:
                path = (ROOT / row[field]).resolve()
                if not path.is_relative_to(ROOT) or not path.is_file():
                    raise ValueError(f"Missing or unsafe {field}: {row[field]}")
    tree = ast.parse((ROOT / "experiments/dependency_memory/navigation_mcp/serve.py").read_text(encoding="utf-8"))
    registered = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
        and any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "tool" for d in node.decorator_list)}
    if registered != {row["mcp"] for row in data["tools"] if row["mcp"]}:
        raise ValueError("Catalog MCP interfaces differ from the existing server registration")
    return data


def markdown(data: dict) -> str:
    tools = data["tools"]
    native = [row["mcp"] for row in tools if row["mcp"]]
    lines = ["# Working agent-tool list", "", f"Updated {data['updated']}. {data['scope']}", "",
        "This is generated from [agent_tools.json](agent_tools.json). Update that catalog, then run",
        "`python scripts/build_agent_tools.py`; `--check` checks freshness and implementation links.", "",
        f"We have **{len(tools)} current capabilities**. The project setup exposes **{len(native)} MCP tools**:",
        ", ".join(f"`{name}`" for name in native) + f". The other {len(tools) - len(native)} are available through CLI commands",
        "using the agent's ordinary shell. Implemented does not mean proven useful in normal coding.", "",
        "[HTML view](agent-tools.html) · [Setup and usage](AGENT_TOOLS_SETUP.md) ·",
        "[Honest findings report](coding-tools-findings-2026-11-08.html)", "",
        "| Tool | Question | Agent interface |", "|---|---|---|"]
    for row in tools:
        interface = f"`{row['mcp']}` + CLI" if row["mcp"] else "CLI"
        lines.append(f"| [{row['name']}](#{row['id']}) | {row['question']} | {interface} |")
    lines += ["", "The underlying source-selection modes (`reader`, `cost`, `bundle`) are policies of",
        "the reader, not extra tools. `full_only` is a CLI escape policy; it is not an MCP server mode.",
        "The ordinary-use setup fixes `bundle` at startup and enables the separate shared-state view.",
        "Frozen experiment profiles keep their own declared menus, state access and source roots."]
    for row in tools:
        lines += ["", f'<a id="{row["id"]}"></a>', "", f"## {row['name']}", "", row["description"], "",
            f"**Availability:** {row['readiness']}", "", f"**Evidence:** {row['evidence']}", "",
            f"**Limit:** {row['limits']}", "", f"**Behavior:** {row['execution']}", "",
            "```powershell", row["cli"], "```", "",
            f"[Guide](../{row['guide']}) · [Implementation](../{row['implementation']})"]
    lines += ["", "## Historical entry points", "", "These remain available for reproduction; setup does not register them as extra MCP tools.", "",
        "| Entry point | Role |", "|---|---|"]
    for row in data["historical"]:
        lines.append(f"| [{row['name']}](../{row['entrypoint']}) | {row['note']} |")
    lines += ["", "## Maintenance", "", "When a tool is added, renamed, exposed through another interface, retired or newly evaluated,",
        "update the canonical catalog in the same change and regenerate both views. Link a primary",
        "finding before upgrading an efficacy claim. Local installation/connection checks belong in",
        "ignored `build/agent-tools/`; they are not new model-study evidence.", ""]
    return "\n".join(lines)


def html(data: dict) -> str:
    cards = []
    for row in data["tools"]:
        interface = f"MCP: {row['mcp']} + CLI" if row["mcp"] else "CLI tool"
        cards.append(f'''<article id="{row['id']}"><span class="interface">{escape(interface)}</span>
<h2>{escape(row['name'])}</h2><p class="question">{escape(row['question'])}</p>
<p>{escape(row['description'])}</p><dl>
<dt>Readiness</dt><dd>{escape(row['readiness'])}</dd>
<dt>Evidence</dt><dd>{escape(row['evidence'])}</dd>
<dt>Limit</dt><dd>{escape(row['limits'])}</dd>
<dt>Behavior</dt><dd>{escape(row['execution'])}</dd></dl>
<pre><code>{escape(row['cli'])}</code></pre>
<p class="links"><a href="../{row['guide']}">Guide</a> · <a href="../{row['implementation']}">Implementation</a></p></article>''')
    historic = "".join(f'<li><a href="../{row["entrypoint"]}">{escape(row["name"])}</a> — {escape(row["note"])}</li>' for row in data["historical"])
    result = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Working agent-tool list · Context Research</title><style>
:root{color-scheme:light;--ink:#203331;--muted:#59665f;--line:#d7dcd3;--green:#17645a;--paper:#f5f3ed}*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.65 "Segoe UI",Arial,sans-serif}main{width:min(1120px,calc(100% - 40px));margin:auto}header{padding:48px 0 30px;border-bottom:1px solid var(--line)}.eyebrow,.interface{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--green);font-weight:650}h1{font:400 clamp(37px,5vw,59px)/1.1 Georgia,serif;letter-spacing:-.035em;margin:18px 0}h2{font:400 28px/1.2 Georgia,serif;margin:12px 0}p{margin:12px 0}a{color:var(--green);text-underline-offset:3px}a:focus-visible{outline:3px solid #b57625;outline-offset:4px}.lead{max-width:850px;font-size:19px}.summary{display:flex;gap:45px;flex-wrap:wrap;padding:22px 0}.summary strong{font:400 34px/1.1 Georgia,serif;display:block}.summary span{font-size:13px;color:var(--muted)}nav{display:flex;gap:18px;flex-wrap:wrap;font-size:14px}.notice{padding:20px 24px;margin:28px 0;background:#e6efe7}.notice p{margin:0}.grid{display:grid;grid-template-columns:1fr 1fr;gap:28px}article{padding:28px;background:#fffefa;border:1px solid var(--line);min-width:0}.question{font-weight:600}.interface{font-size:11px}dl{font-size:14px}dt{font-weight:650;margin-top:14px}dd{margin:3px 0 0;color:var(--muted)}pre{font-size:12px;background:#f0f2eb;padding:15px;white-space:pre-wrap;overflow-wrap:anywhere}code{font-family:Consolas,monospace}.links{font-size:13px}section{padding:32px 0;border-bottom:1px solid var(--line)}li+li{margin-top:12px}.fine{font-size:13px;color:var(--muted)}footer{padding:25px 0 40px;font-size:13px}details summary{cursor:pointer;font-weight:600}details[open] summary{margin-bottom:20px}@media(max-width:720px){.grid{grid-template-columns:1fr}article{padding:22px}.summary{gap:26px}.summary strong{font-size:30px}.lead{font-size:17px}header{padding-top:32px}}@media print{body{background:white;font-size:10pt}.grid{display:block}article{break-inside:avoid;margin-bottom:16px}header{padding-top:0}h1{font-size:30pt}nav{display:none}}
</style></head><body><main><header><div class="eyebrow">Context Research · Working inventory · ''' + escape(data["updated"]) + '''</div>
<h1>What can our agents actually use?</h1><p class="lead">@@TOTAL@@ implemented capabilities, with their interfaces, purpose and evidence limits. This catalog covers tools built in this repository; normal shell, editing and testing capabilities still come from the host agent.</p>
<div class="summary"><div><strong>@@TOTAL@@</strong><span>Current capabilities</span></div><div><strong>@@MCP@@</strong><span>MCP tools in project setup</span></div><div><strong>@@CLI@@</strong><span>Additional CLI capabilities</span></div></div>
<nav aria-label="Related documents"><a href="AGENT_TOOLS_SETUP.md">Setup &amp; usage</a><a href="AGENT_TOOLS.md">Markdown list</a><a href="agent_tools.json">Editable catalog</a><a href="coding-tools-findings-2026-11-08.html">Findings report</a></nav></header>
<div class="notice"><p><strong>MCP tools:</strong> <code>code_map</code>, <code>code_read</code>, <code>code_state</code>. The reader’s <code>reader</code>, <code>cost</code> and <code>bundle</code> modes are policies, not separate tools. Project setup uses <code>bundle</code> plus the shared-state view; frozen studies keep their own contracts.</p></div>
<div class="grid">''' + "\n".join(cards) + '''</div>
<section><h2>How to use the list</h2><p>Start with a map, read the relevant definition, then ask for relationships, shared state or likely tests when needed. Use the batch planner for coordinated edits. The probe planner needs an explicit decision model; the witness checker needs real tests and a matching test runtime.</p><p class="fine">Replace ROOT, SYMBOL, MODEL.json, BASE_COMMIT and TEST_PYTHON in the examples with real values. Refresh symbol IDs after edits. Source budgets are UTF-8 bytes, not model tokens. Static source tools do not execute target code; the witness checker does execute supplied tests.</p></section>
<section><details><summary>Historical entry points preserved for reproduction</summary><ul>''' + historic + '''</ul></details></section>
<footer>Update <a href="agent_tools.json">docs/agent_tools.json</a> when tools or evidence change, then run <code>python scripts/build_agent_tools.py</code>. Both views are generated from this one catalog. No practical gain over ordinary coding has yet been established.</footer>
</main></body></html>
'''
    count = len(data["tools"])
    native_count = sum(bool(row["mcp"]) for row in data["tools"])
    return result.replace("@@TOTAL@@", str(count)).replace("@@MCP@@", str(native_count)).replace("@@CLI@@", str(count - native_count))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = read_catalog()
    for path, content in ((MARKDOWN, markdown(data)), (HTML, html(data))):
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Stale tool list: {path.relative_to(ROOT)}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"{'Verified' if args.check else 'Built'} {len(data['tools'])} capabilities and {sum(bool(t['mcp']) for t in data['tools'])} MCP interfaces; no model calls.")


if __name__ == "__main__":
    main()
