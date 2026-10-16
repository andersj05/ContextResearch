"""GPT-5.6 Luna subscription adapter; no API key, fallback, or implicit retry."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import gzip
import json
import shutil
import subprocess
import tempfile
import threading

from ..rollback_pilot.records import digest, strict_loads, wire
from ..rollback_pilot.subscription import profile
from ..rollback_pilot.subscription.process import AppServer, ProtocolError
from ..rollback_pilot.subscription.transport import check_quota, quota_snapshot
from ..rollback_checkpoint_v7.client import check_config, check_mcp_inventory
from ..rollback_parallel_v8.transport import executable_sha256
from ..rollback_math_followup_v4.observe import collect, safe_reason
from .tasks import SCHEMA

MODEL = "gpt-5.6-luna"
EFFORT = "low"
MAX_REQUEST_BYTES = 32768


def thread_parameters(cwd, provider=profile.PROVIDER):
    result = profile.thread_parameters(cwd, provider)
    result["model"] = MODEL
    return result


def turn_parameters(thread, text):
    if len(text.encode("utf-8")) > MAX_REQUEST_BYTES:
        raise ValueError("Request exceeds frozen byte limit")
    return {"threadId": thread, "input": [{"type": "text", "text": text, "text_elements": []}],
            "environments": [], "runtimeWorkspaceRoots": [], "model": MODEL, "effort": EFFORT,
            "summary": "none", "serviceTierForTurn": "default", "outputSchema": SCHEMA}


def inspect_thread(server, started, global_path, provider):
    if started.get("model") != MODEL or started.get("modelProvider") != provider:
        raise ProtocolError("model_or_provider_mismatch")
    thread = started["thread"]
    if started.get("runtimeWorkspaceRoots") or thread.get("turns") or thread.get("environments"):
        raise ProtocolError("unexpected_workspace_or_prior_state")
    sources = {str(Path(p).resolve()).casefold() for p in started.get("instructionSources", [])}
    if sources != {str(Path(global_path).resolve()).casefold()}:
        raise ProtocolError("unexpected_instruction_source")
    return check_mcp_inventory(server.rpc("mcpServerStatus/list", {
        "threadId": thread["id"], "detail": "full", "limit": 100}))


def audit_payload(body, text, global_text):
    allowed = {"client_metadata", "include", "input", "model", "parallel_tool_calls", "prompt_cache_key",
               "reasoning", "store", "stream", "text", "tool_choice"}
    if set(body) - allowed or body.get("model") != MODEL:
        raise ValueError("Unexpected model or state channel")
    if body.get("reasoning") != {"effort": EFFORT, "context": "all_turns"} or body.get("store") is not False or body.get("stream") is not True:
        raise ValueError("Unexpected reasoning/storage settings")
    messages, embedded = [], []
    for item in body.get("input", []):
        if item.get("type") == "additional_tools":
            embedded.append(item)
            continue
        if item.get("type") != "message" or item.get("role") not in {"developer", "user"}:
            raise ValueError("Unexpected history or input channel")
        if any(c.get("type") != "input_text" for c in item.get("content", [])):
            raise ValueError("Unexpected non-text input")
        messages.extend((item["role"], c["text"]) for c in item["content"])
    expected = [("developer", profile.BASE), ("developer", profile.DEVELOPER),
                ("user", "# AGENTS.md instructions\n\n<INSTRUCTIONS>\n" + global_text.strip() + "\n</INSTRUCTIONS>"),
                ("user", text), ("developer", profile.GUARD)]
    if messages != expected:
        raise ValueError("Unexpected instructions, environment or history")
    metadata = strict_loads(body.get("client_metadata", {}).get("x-codex-turn-metadata", "null"))
    if type(metadata) is not dict or metadata.get("model") != MODEL or metadata.get("reasoning_effort") != EFFORT:
        raise ValueError("Unexpected model metadata")
    namespaces = metadata.get("tool_namespaces_info")
    if digest(wire(namespaces)) != "4f732d668195449da0c12a31b44f961370abf1a7a850b648381c2d1dbd3ebb82":
        raise ValueError("Unrecognized namespace metadata")
    if len(embedded) != 1 or embedded[0].get("role") != "developer":
        raise ValueError("Unexpected embedded tool declarations")
    registry_hash = digest(wire(embedded[0].get("tools")))
    if registry_hash != "2286c3f27f478c822a65fb9b3c668b6b11cd64ebc79b5be88e5c1cce3f13ad04":
        raise ValueError("Unrecognized embedded tool registry")
    if body.get("text", {}).get("format", {}).get("schema") != SCHEMA:
        raise ValueError("Unexpected output schema")
    size = len(wire(body).encode("utf-8"))
    if size > MAX_REQUEST_BYTES + 18000:
        raise ValueError("Actual serialized request exceeds envelope")
    return {"model": MODEL, "effort": EFFORT, "registry_sha256": registry_hash, "visible_messages": len(messages),
            "namespace_sha256": digest(wire(namespaces)),
            "declared_helpers": ["list_mcp_resource_templates", "list_mcp_resources", "read_mcp_resource"],
            "prior_state_items": 0, "actual_serialized_bytes": size,
            "scope": "installed-client loopback serialization only; server internals unobserved"}


def loopback_case(executable, global_path, scratch, case):
    text = wire({"task": "Unauthenticated software fixture; return the supplied fixture answer."})
    answer = wire({"answer": "1", "explanation": "Synthetic transport fixture."})
    observed = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            observed.append({"auth": "Authorization" in self.headers, "body": strict_loads(raw.decode())})
            item = {"id": "fixture_message", "type": "message", "role": "assistant", "status": "completed",
                    "content": [{"type": "output_text", "text": answer, "annotations": []}]}
            if case == "tool":
                item = {"id": "fixture_tool", "type": "custom_tool_call", "name": "exec", "call_id": "fixture_tool",
                        "input": "text(await tools.list_mcp_resources({}));"}
            items = [item, {**item, "id": "second"}] if case == "duplicate" else [item]
            response = {"id": "fixture_response", "status": "completed", "output": items,
                        "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2,
                                  "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}}}
            if case == "missing_usage":
                response.pop("usage")
            events = [{"type": "response.created", "response": {"id": "fixture_response", "status": "in_progress", "output": []}}]
            events += [{"type": "response.output_item.done", "output_index": i, "item": item} for i, item in enumerate(items)]
            events += [{"type": "response.completed", "response": response}]
            if case == "truncated":
                events = events[:1]
            status, content_type = (503, "application/json") if case == "http_503" else (200, "text/event-stream")
            content = b'{"error":{"message":"fixture"}}' if status == 503 else "".join("data: " + wire(e) + "\n\n" for e in events).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    overrides = ('model_provider="inspectable_mock"', 'model_providers.inspectable_mock.name="Local fixture"',
                 f'model_providers.inspectable_mock.base_url="http://127.0.0.1:{http.server_port}"',
                 'model_providers.inspectable_mock.requires_openai_auth=false',
                 'model_providers.inspectable_mock.request_max_retries=0', 'model_providers.inspectable_mock.stream_max_retries=0',
                 'model_providers.inspectable_mock.supports_websockets=false', 'model_providers.inspectable_mock.wire_api="responses"')
    accepted, reason, observation = False, None, {}
    try:
        with tempfile.TemporaryDirectory(dir=scratch) as cwd:
            server = AppServer(executable, cwd, profile.OVERRIDES + overrides, timeout=30)
            try:
                server.initialize()
                check_config(server.rpc("config/read", {"includeLayers": False})["config"], provider=False)
                started = server.rpc("thread/start", thread_parameters(cwd, "inspectable_mock"))
                inspect_thread(server, started, global_path, "inspectable_mock")
                thread = started["thread"]["id"]
                turn = server.rpc("turn/start", turn_parameters(thread, text))["turn"]["id"]
                try:
                    response = collect(server, thread, turn, timeout=30, observation=observation)
                    accepted = response.text == answer
                except (ProtocolError, ValueError) as error:
                    reason = safe_reason(error)
            finally:
                server.close()
    finally:
        http.shutdown()
        http.server_close()
    if len(observed) != 1 or observed[0]["auth"] or accepted != (case == "success"):
        raise ValueError("Loopback acceptance, no-retry or credential-isolation check failed: " + case)
    audit = audit_payload(observed[0]["body"], text, Path(global_path).read_text(encoding="utf-8"))
    if case == "tool" and reason != {"reason_code": "tool_or_external_information_attempt"}:
        raise ValueError("Tool rejection was not observed")
    return {"case": case, "accepted": accepted, "reason": reason, "http_requests": len(observed),
            "audit": audit, "real_model_calls": 0, "observation": observation}


def preflight(root):
    executable = Path(shutil.which("codex") or "codex.exe").resolve()
    global_path = Path.home() / ".codex" / "AGENTS.md"
    scratch = Path(root) / "tmp" / "inspectable-client"
    scratch.mkdir(parents=True, exist_ok=True)
    server = AppServer(executable, scratch, profile.OVERRIDES + profile.PROVIDER_OVERRIDES)
    try:
        server.initialize()
        account = (server.rpc("account/read", {"refreshToken": False}).get("account") or {}).get("type")
        if account != "chatgpt":
            raise ProtocolError("ChatGPT_subscription_signin_required")
        quota = quota_snapshot(server.rpc("account/rateLimits/read", {}))
        check_quota(quota)
        check_config(server.rpc("config/read", {"includeLayers": False})["config"])
        catalog = server.rpc("model/list", {"includeHidden": True})
        if catalog.get("nextCursor") is not None:
            raise ValueError("Model catalog pagination must be resolved")
        selected = next((r for r in catalog.get("data", []) if r.get("model") == MODEL), None)
        listed = selected is not None
        if not listed or EFFORT not in {r["reasoningEffort"] for r in selected.get("supportedReasoningEfforts", [])}:
            raise ValueError("Requested model and effort are not in the subscription catalog")
    finally:
        server.close()
    cases = []
    for case in ("success", "http_503", "truncated", "missing_usage", "duplicate", "tool"):
        cases.append(loopback_case(executable, global_path, scratch, case))
        print(json.dumps({"loopback": case, "passed": True}), flush=True)
    return {"model": MODEL, "effort": EFFORT, "executable": str(executable), "global_instructions": str(global_path),
            "client_version": subprocess.check_output([str(executable), "--version"], text=True).strip(),
            "executable_sha256": executable_sha256(executable),
            "global_instructions_sha256": digest(global_path.read_text(encoding="utf-8")),
            "configuration_sha256": digest(str(profile.OVERRIDES + profile.PROVIDER_OVERRIDES)),
            "model_listed": listed, "account_type": account, "quota": quota, "cases": cases,
            "audit_passed": True, "immutable_model_revision": None, "real_model_calls": 0}


class Transport:
    def __init__(self, checked, scratch):
        if checked.get("audit_passed") is not True or checked.get("model") != MODEL or checked.get("effort") != EFFORT:
            raise ValueError("Matching model and effort loopback preflight required")
        self.checked, self.scratch = checked, Path(scratch)
        self.scratch.mkdir(parents=True, exist_ok=True)

    def generate(self, text):
        checked = self.checked
        if executable_sha256(checked["executable"]) != checked["executable_sha256"]:
            raise ValueError("Client binary changed after preflight")
        if digest(Path(checked["global_instructions"]).read_text(encoding="utf-8")) != checked["global_instructions_sha256"]:
            raise ValueError("Global instructions changed after preflight")
        if digest(str(profile.OVERRIDES + profile.PROVIDER_OVERRIDES)) != checked["configuration_sha256"]:
            raise ValueError("Client configuration changed after preflight")
        with tempfile.TemporaryDirectory(dir=self.scratch) as cwd:
            server = AppServer(checked["executable"], cwd, profile.OVERRIDES + profile.PROVIDER_OVERRIDES)
            observation = {}
            try:
                server.initialize()
                if (server.rpc("account/read", {"refreshToken": False}).get("account") or {}).get("type") != "chatgpt":
                    raise ProtocolError("ChatGPT_subscription_signin_required")
                check_quota(quota_snapshot(server.rpc("account/rateLimits/read", {})))
                check_config(server.rpc("config/read", {"includeLayers": False})["config"])
                started = server.rpc("thread/start", thread_parameters(cwd))
                inventory = inspect_thread(server, started, checked["global_instructions"], profile.PROVIDER)
                thread = started["thread"]["id"]
                turn = server.rpc("turn/start", turn_parameters(thread, text))["turn"]["id"]
                response = collect(server, thread, turn, timeout=180, observation=observation)
                return {"text": response.text, "usage": vars(response.usage),
                        "metadata": {"requested_model": MODEL, "session_model": started["model"], "effort": EFFORT,
                                     "immutable_model_revision": None, "mcp_inventory": inventory,
                                     "protocol_observation": observation}}
            except ProtocolError as error:
                raise ProtocolError(json.dumps({**safe_reason(error), "observation": observation})) from None
            finally:
                server.close()
