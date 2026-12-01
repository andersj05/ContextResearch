import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.native_tool_transfer import test_runner
from experiments.dependency_memory.decision_tools import test_fresh
runtime=Path.home()/'AppData/Local/ContextResearch/pilot-20261116/task-runtime-v2/Scripts/python.exe'
test_runner.common.PYTHON=runtime
test_fresh.common.PYTHON=runtime
names=[
'experiments.dependency_memory.decision_tools.test_fresh.FreshTests.test_source_origin_and_guarded_spawn_work_in_real_pytest_wrapper',
'experiments.dependency_memory.native_tool_transfer.test_runner.RunnerTests.test_native_source_and_spawn_work_through_real_guarded_test_entry',
'experiments.dependency_memory.native_tool_transfer.test_runner.RunnerTests.test_root_conftest_fixtures_are_visible_with_external_config_location',
'experiments.dependency_memory.native_tool_transfer.test_runner.RunnerTests.test_source_metadata_plugin_starts_before_import_with_strict_warnings',
'experiments.dependency_memory.inspectable_math_repeats.test_repeat.RepeatTests.test_recoverable_unknown_continues_without_retry',
'experiments.dependency_memory.inspectable_repair.test_lab.RunTests.test_started_allocation_cannot_be_retried']
print('Unchanged scoped tests; only two historical common.PYTHON paths redirected to restored pinned runtime.',flush=True)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(names))
raise SystemExit(not result.wasSuccessful())
