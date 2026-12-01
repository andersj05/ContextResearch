import base64
from pathlib import Path
import tempfile
import unittest
from .grading import apply


class PatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def change(self,path,before,after):
        enc=lambda b:base64.b64encode(b).decode() if b is not None else None
        return {'path':path,'before_b64':enc(before),'after_b64':enc(after)}
    def test_locale_sources_are_graded(self):
        path='src/humanize/locale/bn_BD/LC_MESSAGES/humanize.po';p=self.root/path;p.parent.mkdir(parents=True);p.write_bytes(b'old')
        result=apply('humanize-471',self.root,[self.change(path,b'old',b'new')])
        self.assertEqual(result,[path]);self.assertEqual(p.read_bytes(),b'new')
    def test_compiled_catalog_cannot_override_source_grade(self):
        path='src/humanize/locale/bn_BD/LC_MESSAGES/humanize.mo'
        self.assertEqual(apply('humanize-471',self.root,[self.change(path,None,b'fake')]),[])
    def test_actor_tests_do_not_weaken_grade(self):
        self.assertEqual(apply('cachetools-441',self.root,[self.change('tests/test_ttl.py',None,b'pass')]),[])
    def test_escaping_path_is_rejected(self):
        with self.assertRaises(ValueError):apply('cachetools-441',self.root,[self.change('../outside',None,b'x')])
    def test_wrong_before_image_is_rejected(self):
        path='src/cachetools/test.py';p=self.root/path;p.parent.mkdir(parents=True);p.write_bytes(b'actual')
        with self.assertRaises(ValueError):apply('cachetools-441',self.root,[self.change(path,b'wrong',b'new')])


if __name__=='__main__':unittest.main()
