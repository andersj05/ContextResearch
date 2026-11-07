"""Post hoc message-contract diagnostic; never changes the primary evaluation."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller_v2 import grading
from experiments.dependency_memory.context_controller_v2.config import RUN,WORK


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def run():
    manifest=read(RUN/'manifest.json')
    if not all((RUN/'episodes'/r['id']/'result.json').exists() for r in manifest['schedule']):
        raise ValueError('Complete primary collection required before sensitivity execution')
    task=next(t for t in manifest['tasks'] if t['id']=='new8')
    destination=RUN/'message_sensitivity'
    destination.mkdir(exist_ok=False)
    (destination/'source_archives').mkdir()
    shutil.copyfile(RUN/'source_archives/new8.tar.gz',destination/'source_archives/new8.tar.gz')
    shutil.copytree(RUN/'reference/new8',destination/'reference/new8')
    relative='tests/test_itsdangerous/test_timed.py'
    original=RUN/'reference/new8'/relative
    target=destination/'reference/new8'/relative
    text=target.read_bytes().decode('utf-8')
    function=next(n for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name=='test_malformed_future_timestamp')
    assertions=[n for n in function.body if isinstance(n,ast.Assert) and 'Malformed' in ast.get_source_segment(text,n)]
    if len(assertions)!=1 or assertions[0].lineno!=assertions[0].end_lineno:
        raise ValueError('Expected exactly one single-line message assertion')
    statement=assertions[0]
    original_lines=text.splitlines(keepends=True)
    lines=list(original_lines)
    ending='\r\n' if lines[statement.lineno-1].endswith('\r\n') else '\n'
    lines[statement.lineno-1]=' '*statement.col_offset+'assert exc_info.value.payload == b"value"'+ending
    changed_lines=[i+1 for i,(before,after) in enumerate(zip(original_lines,lines)) if before!=after]
    if changed_lines!=[statement.lineno]:
        raise ValueError('Diagnostic must change exactly the selected assertion line')
    target.write_bytes(''.join(lines).encode('utf-8'))
    provenance=dict(kind='Post hoc sensitivity, not a new primary score or model experiment',
        plan_sha256=sha(RUN/'SENSITIVITY_PLAN.md'),primary_manifest_sha256=sha(RUN/'manifest.json'),
        original_test_sha256=sha(original),diagnostic_test_sha256=sha(target),
        source_archive_sha256=sha(destination/'source_archives/new8.tar.gz'),
        replaced_function=function.name,replaced_line=statement.lineno,
        changed_lines=changed_lines,all_other_test_bytes_preserved=True,
        change='Replace only the added regression message-word assertion with the explicitly requested payload assertion; retain exception type, date_signed and every other test.')
    save(destination/'provenance.json',provenance)
    # The frozen grader runs in this separate process against separate copied
    # inputs. Its production filtering, runtime, test seed and limits are reused.
    grading.RUN=destination
    grading.WORK=WORK/'message-sensitivity'
    base=grading.grade(task,destination=destination/'base.json')
    reference=grading.grade(task,reference=True,destination=destination/'reference.json')
    if base['success'] or not reference['success'] or not base.get('counts',{}).get('failure'):
        raise ValueError('Sensitivity base/reference gate failed; retain records')
    rows=[]
    for row in manifest['schedule']:
        if row['task_id']!='new8':continue
        folder=RUN/'episodes'/row['id']
        primary=read(folder/'result.json')
        result=grading.grade(task,changes=read(folder/'changes.json'),destination=destination/(row['id']+'.json'))
        rows.append(dict(id=row['id'],arm=row['arm'],repeat=row['repeat'],primary_success=primary['success'],
                         diagnostic_success=result['success'],diagnostic_counts=result.get('counts'),
                         primary_grade_sha256=sha(folder/'grade.json'),production_changes_sha256=sha(folder/'changes.json')))
    report=dict(**provenance,base_fails=True,reference_passes=True,records=rows,
                changed_outcomes=[r['id'] for r in rows if r['primary_success']!=r['diagnostic_success']],
                limitation='Exploratory contract sensitivity motivated by an observed failure. Primary results and practical gate are unchanged.')
    save(destination/'report.json',report)
    print(json.dumps(report,indent=2))


if __name__=='__main__':run()
