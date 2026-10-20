"""Check that the readable natural-study export contains every exact saved reply."""
import argparse
from collections import Counter
from datetime import datetime,timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ARMS={'initial','keep','frame_fixed','answer_only','remove'}


class Readout(HTMLParser):
    def __init__(self,calls,tasks):
        super().__init__(convert_charrefs=True)
        self.calls=calls;self.tasks=set(tasks);self.frames=[];self.task_ids=[]
        self.heading=None;self.pending=None;self.response=None;self.parts=[]
        self.rendered={};self.links=[]

    def handle_starttag(self,tag,attributes):
        attrs=dict(attributes)
        if tag=='details':
            identity=attrs.get('id');self.frames.append(identity)
            if identity in self.tasks:self.task_ids.append(identity)
        if tag=='h3':self.heading=[]
        if tag=='pre' and self.pending:
            assert self.response is None
            self.response=self.pending;self.pending=None;self.parts=[]
        if tag=='a':self.links.append(attrs.get('href'))

    def handle_data(self,text):
        if self.heading is not None:self.heading.append(text)
        if self.response is not None:self.parts.append(text)

    def handle_endtag(self,tag):
        if tag=='h3' and self.heading is not None:
            arm=''.join(self.heading).split(':',1)[0];self.heading=None
            identity=next((i for i in reversed(self.frames) if i in self.tasks),None)
            self.pending=identity+'--'+arm if identity and arm in ARMS else None
        if tag=='pre' and self.response is not None:
            identity=self.response;actual=''.join(self.parts)
            assert identity in self.calls and identity not in self.rendered
            c=self.calls[identity]
            assert actual==c.get('text',json.dumps(c.get('error',{}))),identity
            self.rendered[identity]=actual;self.response=None;self.parts=[]
        if tag=='details':
            assert self.frames
            self.frames.pop()


def validate(directory):
    directory=Path(directory).resolve()
    data=json.loads((directory/'all_results.json').read_text(encoding='utf-8'))
    calls=data['calls'];identities=[t['id'] for t in data['tasks']]
    parser=Readout(calls,identities)
    parser.feed((directory/'index.html').read_text(encoding='utf-8'));parser.close()
    assert not parser.frames and parser.response is None
    assert len(identities)==768 and set(parser.task_ids)==set(identities) and len(parser.task_ids)==768
    assert set(parser.rendered)==set(calls)
    assert set(data['receipt_sources'])==set(calls)==set(data['receipt_sha256'])
    for identity,relative in data['receipt_sources'].items():
        path=(ROOT/relative).resolve()
        assert path.is_relative_to(ROOT)
        assert sha256(path.read_bytes()).hexdigest()==data['receipt_sha256'][identity]
        assert json.loads(path.read_text(encoding='utf-8'))==calls[identity]
    assert parser.links==['all_results.json']
    assert (directory/parser.links[0]).is_file()
    counts=dict(Counter(c['status'] for c in calls.values()))
    assert counts.get('received',0)==data['audit']['received']
    assert counts.get('unknown',0)==data['audit']['unknown']
    return {'passed':True,'verified_utc':datetime.now(timezone.utc).isoformat(),
        'task_details':len(identities),'exact_rendered_receipts':len(parser.rendered),
        'statuses':counts,'source_receipts_verified':len(calls),'new_model_calls':0,
        'files':{name:{'bytes':(directory/name).stat().st_size,
            'sha256':sha256((directory/name).read_bytes()).hexdigest()} for name in ('index.html','all_results.json','audit.json')},
        'validator_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
        'scope':'Every exact model response or unknown error is HTML-decoded and compared with the JSON export, then every exported receipt is compared with its original source and hash. This is a completeness/integrity check, not provider authentication.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=validate(a.directory);a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
