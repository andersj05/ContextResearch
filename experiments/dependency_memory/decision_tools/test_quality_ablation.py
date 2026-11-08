import unittest
from .quality_ablation import archive_check, literal_read_arguments, source_ranges
import hashlib


class QualityAblationTests(unittest.TestCase):
    def test_literal_question_and_following_command_are_separated(self):
        value = literal_read_arguments('"pwsh.exe" -Command "& python .context-tool/reader.py read \'a.py:f@1\' --question \'semicolon; in literal?\' --detail full; Get-Content other.py"')
        self.assertEqual(value['question'], 'semicolon; in literal?')
        self.assertEqual(value['targets'], ['a.py:f@1'])
        self.assertEqual(value['detail'], 'full')

    def test_double_quoted_literals_and_numeric_flags(self):
        value = literal_read_arguments('"pwsh.exe" -Command \'python .context-tool/reader.py read "a.py:f@1" --question "Which branch?" --start-line 4 --max-bytes 2400\'')
        self.assertEqual((value['question'],value['start_line'],value['max_bytes']),('Which branch?',4,2400))

    def test_dynamic_duplicate_and_multiple_read_commands_rejected(self):
        for tail in ('a --question "$secret"', 'a --question x --question y', 'a | another',
                     'a; python .context-tool/reader.py read b', 'a --unknown x'):
            with self.subTest(tail=tail), self.assertRaises(ValueError):
                literal_read_arguments('"pwsh.exe" -Command \'python .context-tool/reader.py read '+tail+"'")

    def test_independent_archive_checker_rejects_altered_text_and_hash(self):
        raw = b'def f():\n    return 1\n'
        item = {'path':'a.py','start_line':1,'end_line':2,'text':raw.decode(),'source_sha256':hashlib.sha256(raw).hexdigest()}
        packet = {'items':[item]}
        self.assertEqual(archive_check(packet, {'a.py':raw}),2)
        self.assertEqual(source_ranges(packet),{('a.py',1),('a.py',2)})
        item['text'] = 'def f():\n    return 2\n'
        with self.assertRaises(ValueError): archive_check(packet, {'a.py':raw})
        item['text'] = raw.decode(); item['source_sha256'] = '0'*64
        with self.assertRaises(ValueError): archive_check(packet, {'a.py':raw})


if __name__ == '__main__':
    unittest.main()
