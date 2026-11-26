"""Find necessary conditions on a single pure Boolean decision from replayable examples."""
from itertools import combinations

from .runtime import Recorder, compile_program, execute, sites


class Probes:
    def __init__(self, tree, function, examples, original):
        self.tree = tree
        self.function = function
        self.examples = examples
        self.original = original
        self.traced = compile_program(tree, trace=True)
        self.records = {}
        self.calls = 0
        self.cache = {}
        for example in examples:
            recorder = Recorder(tree)
            result = self.run(example, recorder)
            baseline = original[example['id']]
            if (result['outcome'] in ('pass', 'fail') and result['outcome'] == baseline['outcome']
                    and result['detail'] == baseline['detail']):
                self.records[example['id']] = recorder

    def run(self, example, recorder):
        self.calls += 1
        return execute(self.traced, self.function, example, recorder)

    def coverage(self, line):
        return [i for i, rec in self.records.items()
                if self.original[i]['outcome'] == 'fail' and not rec.visits.get(line)]

    def force(self, line, example):
        key = line, example['id']
        if key not in self.cache:
            results = []
            for action in (False, True):
                rec = Recorder(self.tree, line, action)
                result = self.run(example, rec)
                status = result['outcome'] if rec.visits.get(line) else 'unknown'
                results.append({'outcome': status, 'detail': result['detail']})
            self.cache[key] = results
        return self.cache[key]

    def inspect(self, line, level='scoped'):
        if line not in sites(self.tree):
            raise ValueError('Select the starting line of an existing if statement')
        misses = self.coverage(line)
        report = dict(line=line, coverage=misses, forcing=[], operands=[], truth=[], trials=[])
        if level == 'coverage':
            return report
        for example in self.examples:
            i = example['id']
            rec = self.records.get(i)
            if not rec or not rec.visits.get(line):
                continue
            if level == 'forcing' and self.original[i]['outcome'] != 'fail':
                continue
            results = self.force(line, example)
            # An unresolved action is allowed in this outer bound on successful actions.
            allowed = [bool(j) for j, a in enumerate(results) if a['outcome'] != 'fail']
            row = dict(id=i, allowed=allowed, outcomes=results, original_visits=rec.visits[line])
            if line in rec.truths: row['truth'] = rec.truths[line]
            if line in rec.values: row['operands'] = rec.values[line]
            report['trials'].append(row)
            if not allowed and self.original[i]['outcome']=='fail':
                report['forcing'].append(i)
        if level == 'forcing':
            return report
        for a,b in combinations(report['trials'],2):
            if not a['allowed'] or not b['allowed'] or set(a['allowed']) & set(b['allowed']):
                continue
            for field in ('operands','truth'):
                if field in a and field in b and a[field]==b[field]:
                    report[field].append([a['id'],b['id']])
        return report


def disposition(report, scope):
    for reason in ('coverage', 'forcing'):
        if report[reason]:
            return reason
    if scope in ('operands','truth') and report['operands']:
        return 'operands'
    if scope == 'truth' and report['truth']:
        return 'truth'
    return 'inconclusive'
