"""Public/trusted materialization and symptom contracts from frozen intake."""
import json
from pathlib import Path
import shutil
import sys
import tomllib
from ...native_tool_transfer.source import extract_source
from .environment import ROOT, RUN, save

OLD = ROOT/'experiments/dependency_memory/results/mcp_policy_transfer_2026-11-08'
PACKAGE = Path(__file__).parent.parent
COHORT = json.loads((OLD/'intake/cohort-selection.json').read_text())['selected']
BEHAVIORS = {
 'markdown-1678': '''Consecutive reference and footnote definitions must all be consumed correctly while preserving following blocks. For references, [a]: http://example.com/a followed on the next line by [b]: http://example.com/b and then === must register both references and render <p>===</p>, not turn the last definition into a heading. A two-space-indented later definition with tab_length=2 is still a definition. Preserve split definitions, optional titles on a separate line, paragraph prefixes/tails, duplicate-reference last-value behavior, and subsequent headings, horizontal rules, quotes and code blocks. With footnotes enabled, consecutive definitions must preserve multiline/lazy continuation and additional paragraphs. A final === belongs inside the last footnote (rendering that footnote text as a heading), not outside as a heading containing the definition marker. Preserve backreferences and output for large sequences of definitions; no new timing threshold is required.''',
 'markdown-1677': '''Abbreviation glossary entries with an empty definition must remain plain text everywhere, including text after inline elements. Nonempty glossary entries must still expand. With glossary HTML='' and W3C='World Wide Web Consortium', the input 'HTML W3C HTML *word* HTML W3C HTML' must leave every HTML plain, wrap each W3C in an abbr with the specified title, and preserve the emphasized word.''',
 'humanize-471': '''Correct Bengali (bn_BD) localization while preserving other locales. Required accepted outputs: naturaltime for three seconds ago: '3 সেকেন্ড সময় আগে'; precisedelta for one minute seven seconds: '1 মিনিট আর 7 সেকন্ড'; intword(2000000): '2.0 মিলিয়ন'; intword(10**30): '1.0 ননিলিয়ন'; intword(10**33): '1.0 ডেসিলিয়ন'; intword(10**100): '1.0 গুগল'; naturalsize(1): '1 বাইট'; naturalsize(42): '42 বাইট'. naturaldelta for 365, 370, 396 and 425 days respectively: 'এক বছর', '1 বছর, 5 দিন', '1 বছর, 1 মাস', '1 বছর, 2 মাস'. Translation source catalogs are production assets. The public-test wrapper recompiles them deterministically before testing.''',
 'humanize-465': '''Turkish tr_TR uses '.' for thousands grouping and ',' for decimal fractions. intcomma(10000000) must be '10.000.000'; intcomma(1234567.89), intcomma('1234567,89') and intcomma('1.234.567,89') must all be '1.234.567,89'. intword(1000000) and intword(1200000) must be '1,0 milyon' and '1,2 milyon'. Preserve other locale behavior and locale activation/deactivation.''',
 'boltons-475': '''iter_splitlines must recognize Unicode U+2028 and U+2029 as line endings, retaining leading and trailing empty lines. Ordinary spaces followed by 28 or 29 must not split lines: 'February 28, or February 29 in a leap year' stays one line. indent must handle these Unicode boundaries together with CRLF and normalize the joined output to LF while adding the requested prefix to each line. Preserve other existing splitlines/indent behavior.''',
 'boltons-474': '''IndexedSet.update must accept multiple iterable arguments, including lists, tuples and one-shot iterators, preserve first-seen item order, remove duplicates and return None. Starting from [1], updating with [2,1,3], [], [3,4,2] must produce [1,2,3,4]. Tuple-valued items such as (1,2) must remain whole items when iterable arguments are flattened; updating with [(1,2)] and [(3,4),(1,2)] yields [(1,2),(3,4)]. Preserve zero/one-argument behavior.''',
 'cachetools-445': '''unittest.mock.create_autospec on an instance of a class with a cachedmethod must allow configuring the method mock's return_value and calling it with either positional or keyword arguments. For a method get(self, value), mock.get(1) and mock.get(value=1) must return the configured value and record their respective arguments. Calling the real cached method through its class without a required instance must raise TypeError. Preserve real descriptor binding, caching, method identity and wrapper metadata.''',
 'cachetools-441': '''A rejected TTLCache insertion whose expiration arithmetic raises OverflowError must leave a consistent, usable cache. With maxsize=1, ttl=timedelta(days=1) and a timer returning datetime.max, assigning key 'overflow' must raise OverflowError. Afterwards that key is absent, len and currsize are zero, iteration is empty, and expire() returns an empty list without failing. Preserve normal cache/expiration behavior.''',
}
# Exact accepted spelling in the pinned Bengali regression.
BEHAVIORS['humanize-471'] = BEHAVIORS['humanize-471'].replace('7 সেকন্ড', '7 সেকেন্ড')
HELPER = ('Optional source_navigation MCP tools are available: code_map locates Python\n'
          'definitions and code_read returns bounded source for their identifiers, with\n'
          'supporting definitions when selected. You may use ordinary search and reads too.\n'
          'Inspect source-view and continuation labels and request more source when needed.')


def task(identity):
    return next(t for t in COHORT if t['identity'] == identity)


def prompt(identity, arm, python):
    if arm not in ('native','reader','cost','bundle'): raise ValueError('Unknown arm')
    return ('Repair the following behavior in this Python repository:\n\n'+BEHAVIORS[identity]+
        '\n\nUse this checkout and installed local tools. Preserve unrelated behavior.\n'
        f'Run public tests with: & "{Path(python).as_posix()}" -I .pilot/run_tests.py\n'
        'The trusted evaluation applies production changes to pristine source with fixed\n'
        'public and regression tests. You may add tests; changing evaluator-facing test\n'
        'or wrapper files cannot weaken the trusted grade. Do not commit.\n\n'+
        (HELPER if arm!='native' else '')+'\n\n'
        'Do not use the network, other repositories, saved sessions or other agents.\n'
        'Finish with a brief repair and test summary.\n')


def materialize(identity, folder, condition='public'):
    if condition not in ('public','base','reference'): raise ValueError('Unknown condition')
    t=task(identity); folder=Path(folder)
    extract_source(OLD/t['archives']['base']['path'],folder)
    record=json.loads((OLD/'qualification'/(t['control_prefix']+'-'+condition)/'grade.json').read_text())
    if condition!='public':
        # Use individually audited saved control files; archive/test hashes are launch inputs.
        previous=Path(record['cwd'])
        for p in (previous/'tests').rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
                q=folder/p.relative_to(previous);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
        if condition=='reference':
            for p in (previous/t['source_root']).rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.mo'):
                    q=folder/p.relative_to(previous);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
    for m in record.get('materializations',[]):
        p=folder/m['path']
        if condition=='public': p.write_bytes(p.read_bytes().replace(b'\n',b'\r\n'))
        # Trusted tests copied above already have declared EOL materialization.
    if identity.startswith('humanize'):
        (folder/'src/humanize/_version.py').write_text('__version__ = "0+intake"\n',encoding='utf-8')
    if identity.startswith('markdown'):
        config=tomllib.loads((folder/'pyproject.toml').read_text(encoding='utf-8'))
        metadata=folder/'.qualification/metadata/Markdown-0.0.dist-info';metadata.mkdir(parents=True)
        (metadata/'METADATA').write_text('Metadata-Version: 2.1\nName: Markdown\nVersion: 0.0\n',encoding='utf-8')
        lines=[]
        for group,entries in config['project']['entry-points'].items():
            lines+=['['+group+']']+[k+' = '+v for k,v in entries.items()]+['']
        (metadata/'entry_points.txt').write_text('\n'.join(lines),encoding='utf-8')
    support=folder/'.pilot';support.mkdir()
    driver=Path(record['command'][2])
    shutil.copyfile(driver,support/'capture.py')
    module=record['command'][record['command'].index('--module')+1]
    args=record['command'];extra=args[args.index('--')+1:] if '--' in args else []
    for key in ('--basetemp','--junitxml'):
        if key in extra:
            pos=extra.index(key);extra[pos+1]=str(support/('pytest-tmp' if key=='--basetemp' else 'junit.xml'))
    config={'module':module,'arguments':extra,'humanize':identity.startswith('humanize')}
    save(support/'test-config.json',config)
    if config['humanize']: shutil.copyfile(OLD/'runtime_assets/polib-1.2.0-py2.py3-none-any.whl',support/'polib.whl')
    (support/'run_tests.py').write_text(WRAPPER,encoding='utf-8',newline='\n')
    return folder


WRAPPER = '''import json,os,sys,runpy,uuid
from pathlib import Path
support=Path(__file__).resolve().parent;root=support.parent
os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONHASHSEED='0',PYTHONUTF8='1')
config=json.loads((support/'test-config.json').read_text())
if config['humanize']:
    sys.path.insert(0,str(support/'polib.whl'));import polib
    for p in (root/'src/humanize/locale').glob('*/LC_MESSAGES/humanize.po'):
        polib.pofile(str(p)).save_as_mofile(str(p.with_suffix('.mo')))
output=Path(sys.argv[1]) if len(sys.argv)>1 else support/('cases-'+uuid.uuid4().hex+'.json')
sys.argv=[str(support/'capture.py'),'--root',str(root),'--module',config['module'],'--output',str(output)]
if config['arguments']:
    sys.argv+=['--','-c',str(root/'pyproject.toml'),'--rootdir',str(root),'--confcutdir',str(root)]+config['arguments']
runpy.run_path(str(support/'capture.py'),run_name='__main__')
'''
