"""Prepare a new smoke payload without rerunning the consumed smoke identity."""
import argparse,json,tomllib
from pathlib import Path
from ..launch_2026_11_16.environment import configure,RUN as PARENT,save
from ...navigation_mcp import isolation,native_probe
from ...navigation_mcp_smoke import workflow

RUN=PARENT/'compatibility-smoke-02'


def corrected(overrides):
    values={k:tomllib.loads('v='+v)['v'] for k,v in (s.split('=',1) for s in overrides)}
    for key in list(values):
        if key.startswith('mcp_servers.') and key.endswith('.enabled') and values[key] is False:
            name=key.removesuffix('.enabled');del values[key]
            values[name]={'enabled':False,'command':'unused-disabled-pilot-server'}
    return [k+'='+native_probe.toml(v) for k,v in values.items()]


def setup():
    configure();workflow.RUN=RUN;workflow.IDENTITY='authored-required-mcp-02'
    original_prepare=isolation.prepare;original_client=isolation.AppServer;original_connect=isolation.connect
    def prepare(label,*args,**kwargs):return original_prepare('model-smoke-02',*args,**kwargs)
    def client(exe,source,overrides,*args,**kwargs):return original_client(exe,source,corrected(overrides),*args,**kwargs)
    def connect(*args,**kwargs):
        result=original_connect(*args,**kwargs)
        record=args[6];record['native_overrides']=corrected(record['native_overrides'])
        return result
    isolation.prepare=prepare;isolation.AppServer=client;isolation.connect=connect


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('prepare','freeze'));args=parser.parse_args()
    setup()
    if args.action=='prepare':return workflow.prepare()
    adapter=RUN/'adapter-bindings.json'
    save(adapter,{'bindings_sha256':workflow.bind_paths([*Path(__file__).parent.glob('*'),
        Path(__file__).parent.parent/'launch_2026_11_16/environment.py'])})
    save(RUN/'validation.json',{'passed':True,'model_admission_authorized':False,
        'scope':'Qualified replacement payload only; original smoke identity remains consumed. No run entry point.',
        'repository_validation':str(PARENT/'validation.json'),'repository_validation_sha256':native_probe.sha(PARENT/'validation.json'),
        'adapter_bindings':str(adapter),'adapter_bindings_sha256':native_probe.sha(adapter)})
    workflow.freeze()


if __name__=='__main__':raise SystemExit(main() or 0)
