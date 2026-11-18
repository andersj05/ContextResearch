"""Narrow native-subscription transport for one text-only handoff decision."""

from contextlib import contextmanager
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import monotonic

from ..rollback_pilot.subscription.process import AppServer

MODEL = "gpt-5.6-luna"
BASE = "Read only the supplied handoff and answer its question. Your single response must satisfy the JSON schema."
SCHEMA = {"type":"object","properties":{"answer":{"type":"string"}},"required":["answer"],"additionalProperties":False}
GLOBAL_NOTE_SHA256 = "263fbf5f86b6338244e956ebe986e34e3aecafb5c061fe95d140a677b8d60714"
OFF = ["shell_tool","unified_exec","shell_snapshot","apps","plugins","remote_plugin","hooks","memories",
       "multi_agent","multi_agent_v2","goals","artifact","computer_use","view_image","image_generation",
       "browser_use","skill_mcp_dependency_install"]
OVERRIDES = ['forced_login_method="chatgpt"','project_doc_max_bytes=0','web_search="disabled"',
             'model_reasoning_effort="low"','approval_policy="never"','sandbox_mode="read-only"',
             'include_environment_context=false','include_permissions_instructions=false',
             'include_collaboration_mode_instructions=false','include_apps_instructions=false',
             'skills.include_instructions=false','skills.bundled.enabled=false','features.skip_host_skill_discovery=true',
             'memories.use_memories=false','memories.generate_memories=false','history.persistence="none"',
             'mcp_servers.node_repl.enabled=false',
             'features.unbounded_connection_retries=false'] + [f"features.{key}=false" for key in OFF]


def client():
    exe = Path(shutil.which("codex.exe") or shutil.which("codex") or "codex")
    version = subprocess.run([str(exe),"--version"],capture_output=True,check=True,text=True).stdout.strip()
    return exe, dict(version=version, sha256=hashlib.sha256(exe.read_bytes()).hexdigest())


@contextmanager
def session(executable):
    with tempfile.TemporaryDirectory(prefix="handoff-participant-") as tmp:
        server = AppServer(executable, tmp, OVERRIDES, timeout=35)
        try:
            server.initialize()
            cfg = server.rpc("config/read",{"includeLayers":False})["config"]
            if any(v.get("enabled",True) for v in (cfg.get("mcp_servers") or {}).values()):
                raise ValueError("An inherited MCP server is enabled")
            if cfg.get("project_doc_max_bytes") != 0 or cfg.get("web_search")!="disabled":
                raise ValueError("Document or web access drift")
            if any(cfg.get("features",{}).get(key) is not False for key in OFF):
                raise ValueError("Tool configuration drift")
            account = server.rpc("account/read",{"refreshToken":False}).get("account") or {}
            if account.get("type") != "chatgpt":
                raise ValueError("Expected an authenticated ChatGPT subscription")
            params = dict(model=MODEL, modelProvider="openai", cwd=tmp, ephemeral=True, environments=[],
                          selectedCapabilityRoots=[], dynamicTools=[], runtimeWorkspaceRoots=[],
                          approvalPolicy="never",sandbox="read-only",baseInstructions=BASE,
                          developerInstructions="Use only the supplied text. Tools are disabled.",
                          allowProviderModelFallback=False)
            started = server.rpc("thread/start",params)
            if started.get("model") != MODEL or started.get("modelProvider")!="openai":
                raise ValueError("Requested model/provider unavailable")
            thread = started["thread"]
            if thread.get("turns") or started.get("runtimeWorkspaceRoots") or thread.get("environments"):
                raise ValueError("Nonempty prior state or workspace")
            common = (Path.home()/".codex"/"AGENTS.md").resolve()
            sources = [Path(x).resolve() for x in started.get("instructionSources",[])]
            if sources != [common] or hashlib.sha256(common.read_bytes()).hexdigest()!=GLOBAL_NOTE_SHA256:
                raise ValueError("Instructions differ from the reviewed, task-independent global CLI note")
            yield server, thread["id"], dict(provider="openai",model=started["model"],sign_in=account["type"],
                                                prior_turns=0,active_mcp=0,project_instructions=0,
                                                common_instruction_sha256=GLOBAL_NOTE_SHA256)
        finally:
            server.close()


def generate(server,thread,prompt):
    params=dict(threadId=thread,input=[{"type":"text","text":prompt,"text_elements":[]}],
                environments=[],runtimeWorkspaceRoots=[],model=MODEL,effort="low",summary="none",
                outputSchema=SCHEMA)
    turn = server.rpc("turn/start",params)["turn"]["id"]
    pending,server.notifications=server.notifications,[]
    answers=[]
    usage=None
    deadline=monotonic()+120
    while monotonic()<deadline:
        msg=pending.pop(0) if pending else server.receive(max(.01,deadline-monotonic()))
        method=msg.get("method",""); p=msg.get("params",{})
        if p.get("threadId",thread)!=thread or p.get("turnId",turn)!=turn:
            raise ValueError("Mismatched session")
        if method in ("model/rerouted","error"):
            raise ValueError("Provider routing or generation error")
        if method=="thread/tokenUsage/updated":
            usage=p.get("tokenUsage",{}).get("total")
        if method in ("item/started","item/completed"):
            item=p.get("item",{})
            if item.get("type") not in ("userMessage","agentMessage","reasoning"):
                raise ValueError("Unexpected tool or external information action")
            if method=="item/completed" and item.get("type")=="agentMessage":
                answers.append(item["text"])
        if method=="turn/completed":
            if p["turn"].get("status")!="completed" or p["turn"].get("id")!=turn:
                raise ValueError("Nonterminal generation")
            break
    else:
        raise TimeoutError("Generation deadline reached")
    fields=("inputTokens","cachedInputTokens","outputTokens","reasoningOutputTokens","totalTokens")
    if (len(answers)!=1 or not isinstance(usage,dict) or any(type(usage.get(k)) is not int or usage[k]<0 for k in fields)
            or usage["totalTokens"]!=usage["inputTokens"]+usage["outputTokens"]
            or usage["cachedInputTokens"]>usage["inputTokens"] or usage["reasoningOutputTokens"]>usage["outputTokens"]):
        raise ValueError("Incomplete reply or usage")
    return dict(text=answers[0],usage={k:usage[k] for k in fields},turn_id=turn)
