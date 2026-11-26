"""Prepare the public-only native editor packets, transport pins and allocation."""
import json
from .data import OUT, PACKAGE, ROOT, read, save, sha, sources

CAP=18000


def packet(name,source,examples):
    lines=['You are debugging a small Python module. Fix the reported behavior for valid inputs. '
           'You may change any part of the implementation. Preserve the public function name and calling convention. '
           'Return the complete replacement Python module as the JSON answer string, without explanation or fences.',
           '', 'Module:', source, '', 'Observed ordinary tests for '+name+' (args are positional):']
    for e in examples:
        lines.append(json.dumps({k:e[k] for k in ('args','expected','actual')},ensure_ascii=False))
    return '\n'.join(lines)+'\n'


def main():
    frame=read(OUT/'intake.json'); files=sources()
    cases={r['program']:r for r in frame['rows']}; packets={}
    for name in frame['sample']:
        data=packet(name,files[f'python_programs/{name}.py'],cases[name]['public']).encode()
        if len(data)>CAP: raise ValueError('packet over budget')
        path=OUT/'packets'/(name+'.txt'); path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data); packets[name]=dict(sha256=sha(data),bytes=len(data))
    schedule=sorted([dict(id=f'{name}-{i}',program=name,repeat=i) for name in frame['sample'] for i in (1,2)],
                    key=lambda r:sha(('dispatch/20261126/'+r['id']).encode()))
    paths=list(PACKAGE.glob('*.py'))+[PACKAGE/'PROTOCOL.md',PACKAGE/'LAUNCH.md',
        OUT/'intake.json',OUT/'sources.json.gz',PACKAGE.parent/'review_editors/live.py',
        PACKAGE.parent/'handoff_reuse/model_session.py',PACKAGE.parent/'rollback_pilot/subscription/process.py']
    pins={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths}
    save(OUT/'freeze.json',dict(upstream=frame['upstream'],packets=packets,schedule=schedule,
        pinned_files=pins,packet_cap=CAP,token_stop=160000,wave_size=4,provider_seed=None))


if __name__=='__main__': main()
