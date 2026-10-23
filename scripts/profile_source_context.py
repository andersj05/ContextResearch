"""Offline source-byte applicability audit; no model quality or cost inference."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.dependency_slice import selector


def profile():
    files=subprocess.check_output(['git','ls-files','*.py'],cwd=ROOT,text=True).splitlines();rows=[]
    for relative in files:
        p=ROOT/relative
        if not relative.startswith(('experiments/dependency_memory/','scripts/')) or '/results/' in relative or p.name.startswith('test_'):continue
        text=p.read_text(encoding='utf-8')
        if len(text.encode('utf-8'))>32768:continue
        try:names=[n.name for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and not n.name.startswith('_')]
        except SyntaxError:continue
        saved=selector.index(text)
        for name in names:
            s=selector.select(saved,text,[name])
            rows.append({'file':relative,'root':name,'source_sha256':selector.sha(text),
                'source_bytes':len(text.encode('utf-8')),'selected_bytes':s['selected_bytes'],
                'index_bytes':selector.retained_bytes(saved),'fallback':s['fallback_reason']})
    return {'new_model_calls':0,'git_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'selector_version':selector.VERSION,'functions':len(rows),'files':len({x['file'] for x in rows}),
        'at_least30percent_reduction':sum(x['selected_bytes']<=.7*x['source_bytes'] for x in rows),
        'fallback_reasons':dict(Counter(x['fallback'] for x in rows)),
        'selector_sha256':hashlib.sha256(Path(selector.__file__).read_bytes()).hexdigest(),
        'scope':'Deterministic byte-only profile of tracked repository implementation files <=32768 UTF-8 bytes and public top-level functions. Functions are related, not independent trials. No execution, model quality, token savings or safety is established.',
        'rows':rows}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=profile()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
