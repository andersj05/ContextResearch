import importlib,json,runpy,sys
from pathlib import Path
root=Path.cwd().resolve()
configuration=json.loads((root/'.witness-output/run.json').read_text(encoding='utf-8'))
sys.path[:0]=[str(root),str(root/'src')]
def observed():
    paths={}
    for name,module in list(sys.modules.items()):
        if any(name==prefix or name.startswith(prefix+'.') for prefix in configuration['modules']):
            value=getattr(module,'__file__',None)
            if value is not None:paths[name]=str(Path(value).resolve())
    roots=[(root/name).resolve() for name in configuration['source_roots']]
    valid=all(name in paths for name in configuration['modules']) and all(
        any(Path(value)==source or Path(value).is_relative_to(source) for source in roots) for value in paths.values())
    return {'paths':paths,'verified':valid}
record={}
try:
    for name in configuration['modules']:importlib.import_module(name)
    record['before']=observed()
    if not record['before']['verified']:raise RuntimeError('Declared imports escape the copied production source')
    if configuration['runner']:
        sys.argv=[configuration['runner']]+configuration['arguments']
        runpy.run_path(configuration['runner'],run_name='__main__')
    else:
        import pytest
        raise SystemExit(pytest.main(configuration['arguments']))
finally:
    record['after']=observed()
    (root/'.witness-output/imports.json').write_text(json.dumps(record,sort_keys=True),encoding='utf-8')
