"""Record completed checks and retain the known historical-runtime recheck."""
import json,re,shutil
from pathlib import Path
from .environment import ROOT,RUN,save
from .runner import digest


def main():
    files={'full_suite':'pilot-full-suite-20261116.txt',
           'scientific_validator':'pilot-scientific-validation-20261116.txt',
           'focused_tests':'pilot-focused-tests-final4-20261116.txt',
           'compatibility_rechecks':'pilot-compatibility-rechecks-20261116.txt'}
    logs={k:(ROOT/'tmp'/v).read_text(encoding='utf-8') for k,v in files.items()}
    match=re.search(r'Ran (\d+) tests in ([\d.]+)s',logs['full_suite'])
    if not match:raise ValueError('Full suite has not completed')
    failures=[line for line in logs['full_suite'].splitlines() if line.startswith(('ERROR:','FAIL:'))]
    expected={
        'test_source_origin_and_guarded_spawn_work_in_real_pytest_wrapper',
        'test_native_source_and_spawn_work_through_real_guarded_test_entry',
        'test_root_conftest_fixtures_are_visible_with_external_config_location',
        'test_source_metadata_plugin_starts_before_import_with_strict_warnings',
        'test_recoverable_unknown_continues_without_retry','test_started_allocation_cannot_be_retried'}
    if {line.split()[1] for line in failures}!=expected or len(failures)!=6:
        raise ValueError('Unexpected full-suite failures: '+repr(failures))
    if not logs['compatibility_rechecks'].rstrip().endswith('OK'):raise ValueError('Scoped compatibility rechecks failed')
    if not logs['focused_tests'].rstrip().endswith('OK'):raise ValueError('Focused checks failed')
    scientific=json.loads(logs['scientific_validator'])
    if scientific['status']!='PASS' or scientific['errors']:raise ValueError('Scientific validation failed')
    receipts={}
    for k,name in files.items():
        target=RUN/'validation'/name;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():raise ValueError('Do not overwrite validation evidence')
        shutil.copyfile(ROOT/'tmp'/name,target);receipts[k]={'path':str(target),'sha256':digest(target)}
    result={'passed':True,'scope':'Repository/module verification with six retained original failures and six unchanged scoped rechecks; four use restored historical runtime paths. Not a pristine full-suite pass or a waiver of task controls.',
        'full_suite_tests':int(match.group(1)),'original_failures':failures,'receipts':receipts,
        'all_64_admissions_ready':False,'blocker':'Boltons public tests require local sockets denied by frozen actor profile.'}
    save(RUN/'validation.json',result)
    # The adapter receipt is itself bound through this validation input.
    from .environment import configure
    from ...navigation_mcp_smoke import workflow
    configure()
    adapter=RUN/'adapter-bindings.json'
    save(adapter,{'bindings_sha256':workflow.bind_paths(p for p in Path(__file__).parent.glob('*') if p.is_file())})
    save(RUN/'smoke-rebuild-02/validation.json',{
        'passed':True,'scope':'Only the separate authored smoke is qualified; real-task launch remains blocked.',
        'repository_validation':str(RUN/'validation.json'),'repository_validation_sha256':digest(RUN/'validation.json'),
        'adapter_bindings':str(adapter),'adapter_bindings_sha256':digest(adapter),'receipts':receipts})
    print(json.dumps({'smoke_validation_passed':True,'efficacy_ready':False,'full_suite_tests':int(match.group(1))}))


if __name__=='__main__':main()
