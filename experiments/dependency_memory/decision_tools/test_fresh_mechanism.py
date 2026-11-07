"""Captured-output phase boundaries must not invent missing source exposure."""
import hashlib
import json
import unittest
from .fresh_mechanism import command_observations, root_coverage
from .exposure import bundle


class MechanismTests(unittest.TestCase):
    def test_definition_coverage_requires_every_body_and_decorator_line(self):
        sources = {'sample.py': b'deco = lambda f: f\n@deco\ndef f():\n    value = 1\n    return value\n'}
        packet = {'roots': ['sample.py:f@2'], 'items': [
            {'path': 'sample.py', 'start_line': 2, 'end_line': 3},
            {'path': 'sample.py', 'start_line': 5, 'end_line': 5}]}
        result = root_coverage(packet, sources)
        self.assertFalse(result['all_roots_complete'])
        self.assertEqual(result['roots'][0]['missing_lines'], [4])
        packet['items'].append({'path': 'sample.py', 'start_line': 4, 'end_line': 4})
        self.assertTrue(root_coverage(packet, sources)['all_roots_complete'])
        packet['roots'] = ['sample.py:unknown@99']
        self.assertIsNone(root_coverage(packet, sources)['all_roots_complete'])

    def event(self, command, output, kind='item.completed'):
        return {'type': kind, 'item': {'id': 'command', 'type': 'command_execution',
                'command': command, 'aggregated_output': output, 'exit_code': 0}}

    def packet(self):
        packet = {'version': 'fixture', 'items': [{'text': 'exact source'}]}
        return packet, [{'response_sha256': hashlib.sha256(bundle.nav.encode(packet)).hexdigest()}]

    def test_boundary_requires_the_receipted_packet_and_counts_utf8_bytes(self):
        packet, receipts = self.packet()
        events = [self.event('rg code', 'é'), self.event('ignored start', 'not counted', 'item.started'),
                  self.event('.context-tool/reader.py read symbol', json.dumps(packet)),
                  self.event('Get-Content more.py', 'tail')]
        report = command_observations(events, receipts)
        self.assertEqual(report['first_read_event_position'], 2)
        self.assertEqual(report['phase_output_bytes']['before_first_captured_read'], 2)
        self.assertEqual(report['captured_output_bytes'], 2 + len(json.dumps(packet).encode()) + 4)
        self.assertEqual(len(report['commands']), 3)

    def test_truncated_or_other_packets_leave_phase_unknown(self):
        packet, receipts = self.packet()
        for output in (json.dumps(packet)[:-4], json.dumps({'different': 'packet'})):
            report = command_observations([self.event('.context-tool/reader.py read symbol', output)], receipts)
            self.assertIsNone(report['first_read_event_position'])
            self.assertEqual(report['commands'][0]['phase'], 'unknown')

    def test_combined_read_and_search_command_is_not_split_into_invented_phases(self):
        packet, receipts = self.packet()
        output = 'ordinary output\n' + json.dumps(packet) + '\nmore output'
        report = command_observations([self.event('rg code; .context-tool\\reader.py read symbol', output)], receipts)
        row = report['commands'][0]
        self.assertTrue(row['helper_command_candidate'])
        self.assertTrue(row['search_or_read_command_candidate'])
        self.assertEqual(row['phase'], 'first_captured_read_command')
        self.assertEqual(report['phase_output_bytes'], {'first_captured_read_command': len(output.encode())})


if __name__ == '__main__':
    unittest.main()
