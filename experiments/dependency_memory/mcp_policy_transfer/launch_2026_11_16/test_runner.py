import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from .runner import execute, verify, snapshot


class FakeProcess:
    pid=100000001
    returncode=0
    def __init__(self, command, **kw):
        self.kw=kw
        kw['stdout'].write(b'{"type":"turn.completed","usage":{"input_tokens":1,"cached_input_tokens":0,"output_tokens":1}}\n')
    def communicate(self, prompt, timeout): pass
    def poll(self): return self.returncode


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);source=self.root/'source';source.mkdir()
        prompt=self.root/'prompt';prompt.write_bytes(b'authored test')
        self.spec={'identity':'authored','source':str(source),'prompt_path':str(prompt),
            'prompt_sha256':hashlib.sha256(prompt.read_bytes()).hexdigest(),'command':['fake'],
            'timeout_seconds':1,'environment':{}}
    def test_all_64_dispositions(self):
        for i in range(64):
            spec=dict(self.spec,identity=str(i));r=execute(spec,self.root/str(i),launch=FakeProcess)
            self.assertEqual(r['identity'],str(i));self.assertFalse(r['timed_out'])
    def test_duplicate_never_launches(self):
        out=self.root/'one';execute(self.spec,out,launch=FakeProcess)
        with self.assertRaises(FileExistsError): execute(self.spec,out,launch=FakeProcess)
    def test_launch_failure_keeps_admission(self):
        def fail(*a,**kw): raise OSError('authored')
        out=self.root/'failure';r=execute(self.spec,out,launch=fail)
        self.assertTrue((out/'admission.json').exists());self.assertEqual(r['failure']['type'],'OSError')
    def test_timeout_kills_tree_and_retains_record(self):
        class Timeout(FakeProcess):
            def communicate(self,*a,**kw): raise subprocess.TimeoutExpired('fake',1)
        with patch('experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.runner.terminate_tree') as kill:
            r=execute(self.spec,self.root/'timeout',launch=Timeout);self.assertTrue(r['timed_out']);kill.assert_called_once()
    def test_interruption_preserves_no_retry_boundary(self):
        class Interrupt(FakeProcess):
            returncode=None
            def communicate(self,*a,**kw): raise KeyboardInterrupt()
        out=self.root/'interrupt'
        with patch('experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.runner.terminate_tree'):
            with self.assertRaises(KeyboardInterrupt): execute(self.spec,out,launch=Interrupt)
        self.assertTrue((out/'admission.json').exists());self.assertFalse((out/'record.json').exists())
        with self.assertRaises(FileExistsError):execute(self.spec,out,launch=FakeProcess)
    def test_binary_snapshot_preserved(self):
        (Path(self.spec['source'])/'binary').write_bytes(b'\x00\xff')
        self.assertEqual(snapshot(self.spec['source'])['binary'],'AP8=')
    def test_no_unqualified_launch(self):
        with self.assertRaises(ValueError):verify({'bindings_sha256':{},'ready':True,'gates':{}})
    def test_drift_refused(self):
        with self.assertRaises(ValueError):verify({'bindings_sha256':{self.spec['prompt_path']:'bad'}})


if __name__=='__main__':unittest.main()
