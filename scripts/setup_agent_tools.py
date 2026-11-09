#!/usr/bin/env python3
"""Prepare, install or check project-local source MCP tools without model calls."""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.navigation_mcp import deployment

SERVER = "contextresearch_sources"
BEGIN = "# BEGIN ContextResearch source tools (managed by scripts/setup_agent_tools.py)"
END = "# END ContextResearch source tools"
TOOLS = {"code_map", "code_read", "code_state"}
BUILD = ROOT / "build/agent-tools"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def config_block(startup: dict) -> str:
    settings = {**startup, "enabled": True, "startup_timeout_sec": 30,
                "tool_timeout_sec": 90, "enabled_tools": sorted(TOOLS)}
    return "\n".join([BEGIN, f"[mcp_servers.{SERVER}]"] + [
        f"{key} = {json.dumps(value, ensure_ascii=True)}" for key, value in settings.items()
    ] + [END]) + "\n"


def update_config(existing: str, startup: dict) -> str:
    """Preserve unrelated TOML values and text; refuse unmanaged name collisions."""
    old = tomllib.loads(existing)
    if BEGIN in existing or END in existing:
        if existing.count(BEGIN) != 1 or existing.count(END) != 1:
            raise ValueError("Malformed managed markers; config not changed")
        begin, end = existing.index(BEGIN), existing.index(END)
        if begin > end:
            raise ValueError("Reversed managed markers; config not changed")
        end += len(END)
        if existing[end:end + 2] == "\r\n":
            end += 2
        elif existing[end:end + 1] == "\n":
            end += 1
        candidate = existing[:begin] + config_block(startup) + existing[end:]
    else:
        if SERVER in old.get("mcp_servers", {}):
            raise ValueError(f"An unmanaged {SERVER} entry already exists; nothing overwritten")
        candidate = existing + ("\n" if existing and not existing.endswith("\n") else "") + config_block(startup)
    parsed = tomllib.loads(candidate)
    old_other, new_other = deepcopy(old), deepcopy(parsed)
    for value in (old_other, new_other):
        if "mcp_servers" in value:
            value["mcp_servers"].pop(SERVER, None)
            if not value["mcp_servers"]:
                value.pop("mcp_servers")
    if old_other != new_other:
        raise ValueError("Refusing a change to unrelated configuration")
    return candidate


def check_python(python: Path) -> dict:
    completed = subprocess.run([str(python), "-I", "-c",
        "import json,sys,importlib.metadata; print(json.dumps({'python':sys.version.split()[0], 'mcp':importlib.metadata.version('mcp')}))"],
        capture_output=True, text=True, timeout=20, check=True)
    info = json.loads(completed.stdout)
    if info["mcp"] != "1.26.0":
        raise ValueError("Use a separate runtime with mcp==1.26.0; existing environments are not modified")
    return info


def install_files(root: Path, python: Path) -> dict:
    source_hashes = {name: digest(ROOT / deployment.BASE / name) for name in deployment.FILES}
    identity = hashlib.sha256(json.dumps({"source": source_hashes, "generator": digest(Path(deployment.__file__)),
        "root": str(root), "python": str(python), "mode": "bundle", "state": True}, sort_keys=True).encode()).hexdigest()[:16]
    target = BUILD / ("source-" + identity)
    if target.exists():
        manifest = json.loads((target / "deployment.json").read_text(encoding="utf-8"))
        for relative, expected in manifest["copied_files_sha256"].items():
            if digest(target / relative) != expected:
                raise ValueError(f"Installed source changed: {relative}; existing files not overwritten")
        if manifest["repository"] != str(root) or manifest["startup"]["command"] != str(python):
            raise ValueError("Existing deployment has a different startup contract")
        return manifest
    return deployment.deploy(target, root, python, mode="bundle", enable_state=True, stdio_loop="blocking")


def connection_check(startup: dict) -> dict:
    """Local JSON-RPC handshake, discovery and map request; no agent/model session."""
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-11-25", "capabilities": {},
            "clientInfo": {"name": "contextresearch-local-setup", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
            "name": "code_map", "arguments": {"query": "SourceTools", "max_bytes": 12000}}},
    ]
    result = subprocess.run([startup["command"], *startup["args"]], cwd=startup["cwd"],
        input="".join(json.dumps(row) + "\n" for row in messages), capture_output=True,
        encoding="utf-8", timeout=90, check=True)
    replies = {row["id"]: row for row in map(json.loads, result.stdout.splitlines())}
    if set(replies) != {1, 2, 3} or any("error" in row for row in replies.values()):
        raise ValueError("MCP handshake/discovery/call failed")
    names = {tool["name"] for tool in replies[2]["result"]["tools"]}
    if names != TOOLS:
        raise ValueError(f"Unexpected tool catalog: {sorted(names)}")
    response = replies[3]["result"]
    if response.get("isError") or len(response["content"]) != 1:
        raise ValueError("Source map returned an MCP error or multiple representations")
    text = response["content"][0]["text"]
    packet = json.loads(text)
    if packet.get("error") or packet["response_bytes"] != len(text.encode("utf-8")):
        raise ValueError("Source map failed or byte accounting disagrees")
    return {"tools": sorted(names), "map_response_bytes": packet["response_bytes"],
        "indexed_python_files": packet["index"]["python_files"],
        "index_limit_hit": packet["index"]["limit_hit"], "model_calls": 0,
        "check": "Local stdio initialization, discovery and source map; not model adoption"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--prepare", action="store_true", help="Prepare and validate a candidate; default, no config changes")
    actions.add_argument("--install", action="store_true", help="Install one managed entry in project .codex/config.toml")
    actions.add_argument("--check", action="store_true", help="Check existing registration and connection")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--python", type=Path, default=ROOT / "build/navigation-mcp-runtime/Scripts/python.exe", help="Python with mcp==1.26.0")
    args = parser.parse_args()
    root, python = args.root.resolve(strict=True), args.python.resolve(strict=True)
    if not root.is_dir() or not python.is_file():
        raise ValueError("Expected repository directory and Python executable")
    runtime = check_python(python)
    config_path = root / ".codex/config.toml"
    if not config_path.resolve().is_relative_to(root):
        raise ValueError("Project configuration resolves outside the target repository")
    existing = config_path.read_text(encoding="utf-8") if config_path.is_file() else ""
    if args.check:
        entry = tomllib.loads(existing).get("mcp_servers", {}).get(SERVER)
        if not entry or not entry.get("enabled", True):
            raise ValueError("Project source tools are not installed/enabled")
        startup = {key: entry[key] for key in ("command", "args", "cwd")}
        if startup["command"] != str(python):
            raise ValueError("Configured runtime differs from --python")
        print(json.dumps({"runtime": runtime, "connection": connection_check(startup), "config": str(config_path)}, indent=2))
        return
    BUILD.mkdir(parents=True, exist_ok=True)
    manifest = install_files(root, python)
    candidate = update_config(existing, manifest["startup"])
    report = {"checked_utc": datetime.now(timezone.utc).isoformat(), "runtime": runtime,
        "connection": connection_check(manifest["startup"]), "config": str(config_path),
        "startup": manifest["startup"], "candidate_sha256": hashlib.sha256(candidate.encode()).hexdigest(),
        "mode": "bundle", "shared_state": True, "installed": False}
    (BUILD / "config.candidate.toml").write_text(candidate, encoding="utf-8", newline="\n")
    if args.install:
        # Only this server changes; no approval, sandbox, auth or model settings.
        current = config_path.read_text(encoding="utf-8") if config_path.is_file() else ""
        if current != existing:
            raise ValueError("Configuration changed during validation; nothing overwritten")
        config_path.parent.mkdir(parents=True, exist_ok=True)
        if candidate != existing:
            config_path.write_text(candidate, encoding="utf-8", newline="\n")
        report["installed"] = True
    (BUILD / "setup-status.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
