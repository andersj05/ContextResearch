"""Apply the frozen split and qualification to every upstream program."""
from pathlib import PurePosixPath

from .data import OUT, read, save, sha, sources
from .runtime import checked_tree, compile_program, examples, execute, sites


def signature(result):
    return result['outcome'], result['detail']


def screen(files, name):
    source = files['python_programs/' + name + '.py']
    original = {'program': name, 'source_sha256': sha(source.encode())}
    tests = 'json_testcases/' + name + '.json'
    corrected = 'correct_python_programs/' + name + '.py'
    if tests not in files or corrected not in files:
        return dict(original, reason='missing JSON examples or reference')
    try:
        tree = checked_tree(source)
        buggy = compile_program(tree)
        control = compile_program(checked_tree(files[corrected]))
    except (SyntaxError, ValueError) as exc:
        return dict(original, reason='unsupported source', detail=str(exc))
    if not sites(tree):
        return dict(original, reason='no if statement')
    public, private, excluded = [], [], []
    for example in examples(files[tests]):
        reference = execute(control, name, example)
        if reference['outcome'] != 'pass':
            excluded.append([example['id'], 'reference ' + reference['outcome']]); continue
        if example['id'] % 2:
            private.append(example); continue
        a, b = (execute(buggy, name, example) for _ in range(2))
        if a['outcome'] not in ('pass','fail') or signature(a) != signature(b):
            excluded.append([example['id'], 'indeterminate original']); continue
        public.append(dict(example, original=a['outcome'], actual=a['detail']))
    fail = [e for e in public if e['original']=='fail'][:2]
    passing = [e for e in public if e['original']=='pass'][:2]
    reason = ('no usable private test' if not private else 'no public failure' if not fail
              else 'no public pass' if not passing else 'eligible')
    return dict(original, reason=reason, public=fail+passing, private=private,
                available_public=len(public), excluded=excluded, lines=list(sites(tree)))


def intake():
    files = sources()
    programs = sorted(PurePosixPath(p).stem for p in files if p.startswith('python_programs/')
                      and not p.endswith('_test.py') and not p.endswith('/node.py'))
    rows = [screen(files, name) for name in programs]
    eligible = [r['program'] for r in rows if r['reason']=='eligible']
    sample = sorted(eligible, key=lambda n: sha(('20261126/'+n).encode()))[:8]
    return dict(upstream=read(OUT/'sources.json.gz')['commit'], rows=rows, sample=sample)


if __name__=='__main__':
    from collections import Counter
    result=intake(); save(OUT/'intake.json', result)
    print(Counter(r['reason'] for r in result['rows']), result['sample'])
