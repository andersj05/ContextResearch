"""Configuration-preservation checks for ordinary-use installation; no model calls."""
import tomllib
import unittest
from scripts.setup_agent_tools import BEGIN, END, SERVER, TOOLS, update_config


class ConfigPreservationTests(unittest.TestCase):
    startup = {"command": "C:/runtime/python.exe", "args": ["-I", "C:/tool/launch.py"], "cwd": "C:/tool"}

    def test_addition_preserves_unrelated_settings(self):
        original = '# Keep this note\nmodel = "unchanged"\n[features]\nexample = false\n[mcp_servers.other]\ncommand = "other"\n'
        result = update_config(original, self.startup)
        self.assertTrue(result.startswith(original))
        parsed = tomllib.loads(result)
        self.assertEqual(parsed["model"], "unchanged")
        self.assertEqual(parsed["mcp_servers"]["other"], {"command": "other"})
        self.assertEqual(set(parsed["mcp_servers"][SERVER]["enabled_tools"]), TOOLS)
        self.assertNotIn("approval_policy", parsed)
        self.assertNotIn("sandbox_mode", parsed)

    def test_repeat_is_idempotent_and_relocation_is_scoped(self):
        original = update_config('', self.startup) + '\n[features]\nexample = true\n'
        self.assertEqual(update_config(original, self.startup), original)
        changed = update_config(original, {**self.startup, "cwd": "D:/new location"})
        self.assertTrue(changed.endswith('\n[features]\nexample = true\n'))
        self.assertEqual(tomllib.loads(changed)["mcp_servers"][SERVER]["cwd"], "D:/new location")

    def test_unmanaged_entry_is_never_overwritten(self):
        with self.assertRaises(ValueError):
            update_config(f'[mcp_servers.{SERVER}]\ncommand = "mine"\n', self.startup)

    def test_malformed_markers_are_rejected(self):
        for source in (BEGIN, END, END + '\n' + BEGIN, BEGIN + '\n' + BEGIN + '\n' + END):
            with self.subTest(source=source), self.assertRaises(ValueError):
                update_config(source, self.startup)

    def test_managed_region_cannot_swallow_other_settings(self):
        with self.assertRaises(ValueError):
            update_config(BEGIN + '\nmodel = "keep me"\n' + END + '\n', self.startup)

    def test_paths_with_spaces_and_quotes_round_trip(self):
        startup = {"command": 'C:/a "quoted" folder/python.exe', "args": ["-I", "C:/with spaces/tool.py"], "cwd": "C:/with spaces"}
        parsed = tomllib.loads(update_config('', startup))["mcp_servers"][SERVER]
        for key, value in startup.items():
            self.assertEqual(parsed[key], value)

    def test_unrelated_toml_dates_are_preserved(self):
        original = 'last_review = 2026-11-08\n'
        parsed = tomllib.loads(update_config(original, self.startup))
        self.assertEqual(parsed['last_review'], tomllib.loads(original)['last_review'])


if __name__ == '__main__':
    unittest.main()
