"""Public packets, restricted behavioral checks and literal source edits."""
import ast
from collections import Counter
import difflib
import doctest
import re
import textwrap

from .grading import sandbox_task

SCHEMA = {"type":"object","properties":{
    "note":{"type":"string"},"expected":{"type":"string"},"check":{"type":"string"},
    "edits":{"type":"array","items":{"type":"object","properties":{
        "start":{"type":"integer"},"end":{"type":"integer"},"text":{"type":"string"}},
        "required":["start","end","text"],"additionalProperties":False}}},
    "required":["note","expected","check","edits"],"additionalProperties":False}
FORMAT = """Use only the supplied original report and public source. The displayed integers are original line numbers in this version. Edits replace inclusive line ranges; for an insertion before N use start=N,end=N-1. Supply replacement code with its exact indentation, omitting displayed line numbers. Limit edits to the named file. An empty edits list keeps it. A check is optional standalone Python using the package's public API, imports, simple in-memory operations and at least one assert. No shell, network, files, processes, external commands, or introspection. Return the requested structured fields. An unused string is empty."""
ROLES={
    "first":"Submit your best production repair now. Read the original issue carefully. Supply edits and a brief note. Leave check and expected empty.",
    "review":"You have the ordinary first review slot before another editor submits a final patch. Use it as you judge most useful: suggest edits, analyze the issue, or request one executable public check with an expected outcome. The next editor gets your review and any actual result.",
    "reader":"Discover one concise executable behavioral check from the original issue that could reveal an incomplete repair. Supply a standalone check plus its expected behavior, even when you suspect the patch is already correct. Use real public calls and an assertion. Leave edits empty. Do not invent a requirement not supported by the issue.",
    "final":"Submit the next production patch against the displayed current source. Keep a correct patch unchanged. Address the original issue and use the actual evidence in the shared command log. Submit edits and a brief reason. Leave expected and check empty."
}
STOP=set("the and with should from that import this when that issue could actual result output using value python error expected line example version click def class self return none true false".split())


def tokens(text):
    return [s for s in re.findall(r"[a-z][a-z0-9_]{2,}",text.lower()) if s not in STOP]


def view(source,issue,base=None):
    lines=source.splitlines()
    width=24000
    priority=set()
    if base is not None:
        for op,_,_,lo,hi in difflib.SequenceMatcher(None,base.splitlines(),lines,autojunk=False).get_opcodes():
            if op!="equal": priority.update(range(max(0,lo-7),min(len(lines),hi+7)))
    if len(source)<=width: return "\n".join(f"{i}: {line}" for i,line in enumerate(lines,1))
    words=Counter(tokens(issue))
    words.update(tokens(issue.splitlines()[0])*4)
    frequency=Counter(w for line in lines for w in set(tokens(line)))
    scores=[]
    for i,line in enumerate(lines):
        present=set(tokens(line))
        score=sum(min(4,words[w])/(1+frequency[w]**.5) for w in present if w in words)
        if re.match(r"\s*(?:class|def|async def) ",line): score*=1.8
        scores.append((score,i))
    used=sum(len(lines[i])+10 for i in priority)
    for score,mid in sorted(scores,key=lambda v:(-v[0],v[1])):
        if score<=0 or used>=width: break
        extra=set(range(max(0,mid-12),min(len(lines),mid+20)))-priority
        cost=sum(len(lines[i])+10 for i in extra)
        if used+cost<=width:
            priority.update(extra)
            used+=cost
    if not priority: priority.update(range(min(160,len(lines))))
    return "\n".join(f"{i+1}: {lines[i]}" for i in sorted(priority))


def packet(task,source,role,log="",focus="",base=None):
    issue=task["title"]+"\n"+task["body"]
    common=(FORMAT+"\n\n"+ROLES[role]+"\n\nOriginal issue\n"+issue[:18000]+"\n\nProduction file "+
            task["file"]+"\n"+view(source,issue,base))
    return common+("\n\nHandoff check\n"+focus if focus else "")+("\n\nCommand log and review\n"+log if log else "")


UNSAFE_EDIT=re.compile(r"(?i)(?:subprocess|socket|ctypes|winreg|os\.system|os\.popen|https?://|__import__\s*\(|\beval\s*\(|\bexec\s*\(|\bopen\s*\(|shutil\.rmtree|read_(?:bytes|text)\s*\(|write_(?:bytes|text)\s*\(|sys\._getframe|__subclasses__)")


def edit(source,changes):
    lines=source.splitlines(keepends=True)
    if not isinstance(changes,list) or len(changes)>15: return source,"invalid edit list"
    last=len(lines)+2
    try:
        for e in sorted(changes,key=lambda v:v["start"],reverse=True):
            a,b,new=e["start"],e["end"],e["text"]
            if type(a)!=int or type(b)!=int or not isinstance(new,str) or not 1<=a<=b+1<=len(lines)+1 or b>=last or len(new)>16000:
                return source,"invalid or overlapping range"
            if UNSAFE_EDIT.search(new): return source,"unsupported production operation"
            last=a
            lines[a-1:b]=[new.rstrip("\n")+"\n"] if new else []
        changed="".join(lines)
        ast.parse(changed)
        return changed,"applied" if changed!=source else "kept"
    except (ValueError,TypeError,KeyError,SyntaxError) as error:
        return source,"invalid "+type(error).__name__


BAD_NAMES={"open","exec","eval","compile","getattr","setattr","delattr","globals","locals","vars","input","breakpoint","exit","quit","help","memoryview"}
BAD_ATTR={"open","read_text","read_bytes","write_text","write_bytes","unlink","system","popen","spawn","start","dump","tofile","load_module","exec_module","get_data","rmtree","remove","load_file","parse_file","parseFile","from_file","fromfile","watch","sleep","kill","install","run_module","run_path"}
LIBS={"datetime","decimal","re","math","io","contextlib","json","itertools","dataclasses","collections","typing","doctest","pprint","unittest","zoneinfo","dateutil","pytest"}


def validate_probe(text,package):
    if not isinstance(text,str) or not text.strip(): return "no check"
    if len(text)>5500: return "check length"
    try: tree=ast.parse(text)
    except SyntaxError: return "invalid syntax"
    nodes=list(ast.walk(tree))
    if not any(isinstance(n,ast.Assert) for n in nodes): return "no assertion"
    for n in nodes:
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            names=[s.name for s in n.names] if isinstance(n,ast.Import) else [n.module or ""]
            if any(name.split(".")[0] not in LIBS|{package} for name in names):
                return "unsupported import"
        if isinstance(n,ast.Name) and (n.id in BAD_NAMES or n.id.startswith("__") and n.id!="__name__"):
            return "unsupported builtin"
        if isinstance(n,ast.Attribute) and (n.attr.startswith("__") or n.attr in BAD_ATTR):
            return "unsupported attribute"
        if isinstance(n,(ast.While,ast.Global,ast.Nonlocal)): return "unsupported operation"
    if UNSAFE_EDIT.search(text): return "unsupported operation"
    return ""


def execute_check(task,source,text):
    reason=validate_probe(text,task["package"])
    if reason: return {"status":"unavailable","reason":reason,"seconds":0}
    tree=ast.parse(text)
    class Coverage(ast.NodeTransformer):
        def visit_Assert(self,node):
            marker=ast.copy_location(ast.parse("print('PILOT_ASSERT_REACHED_11_23')").body[0],node)
            return [marker,node]
    instrumented=ast.unparse(ast.fix_missing_locations(Coverage().visit(tree)))
    run=sandbox_task(task,source,False,["probe"],probe=instrumented)
    reached="PILOT_ASSERT_REACHED_11_23" in run["tail"]
    if run["rc"]==0: status="pass" if reached else "unreached"
    elif run["rc"]==124: status="timeout"
    elif "AssertionError" in run["tail"] and reached: status="assertion failed"
    else: status="exception"
    return {"status":status,"reached":reached,"detail":run["tail"].replace("PILOT_ASSERT_REACHED_11_23","").strip()[-600:],
            "seconds":run["seconds"]}


def literal(task):
    body=task["body"]
    blocks=[m.group(1) for m in re.finditer(r"```(?:python|py|python3|pycon)?[ \t]*\r?\n(.*?)```",body,re.S|re.I)]
    if ">>>" in body and not blocks: blocks.append(body)
    for raw in blocks:
        block=textwrap.dedent(raw).strip()
        if not validate_probe(block,task["package"]): return block
        try: examples=doctest.DocTestParser().get_examples(block)
        except ValueError: continue
        statements=[]
        for ex in examples:
            if ex.exc_msg or "..." in ex.want: break
            line=ex.source.strip()
            if ex.want and line.startswith("print("):
                statements+=["import io, contextlib","_captured = io.StringIO()","with contextlib.redirect_stdout(_captured):",
                             textwrap.indent(line,"    "),"assert _captured.getvalue().rstrip('\\n') == "+repr(ex.want.rstrip("\n"))]
            else:
                statements.append("assert repr("+line+") == "+repr(ex.want.strip()) if ex.want else ex.source.rstrip())
        else:
            candidate="\n".join(statements)
            if not validate_probe(candidate,task["package"]): return candidate
    return ""
