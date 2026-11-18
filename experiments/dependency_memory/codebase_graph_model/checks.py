"""Deterministic finite checks against independent enumerative formulations."""
import hashlib
import itertools
import json
from pathlib import Path
import platform

from .model import (Atom, Fact, Query, Schema, decode_incidence, encode_incidence,
                    evaluate, lift_path, projected_witnesses)

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
RESULT = PACKAGE.parent / 'results' / 'codebase_graph_model_2026-11-14'


def assignment_answers(schema, facts, query):
    """Reference: complete assignments, no frontier extension or lineage code."""
    variables = sorted({term for atom in query.atoms for term in atom.terms if term.startswith('?')})
    atoms = {(fact.relation, fact.arguments) for fact in facts}
    answers = set()
    for values in itertools.product(schema.entities, repeat=len(variables)):
        binding = dict(zip(variables, values))
        def resolve(term):
            return binding[term] if term.startswith('?') else term
        if all((atom.relation, tuple(map(resolve, atom.terms))) in atoms for atom in query.atoms):
            answers.add(tuple(map(resolve, query.output)))
    return answers


def path_query(length):
    return Query(tuple(Atom('edge', (f'?v{i}', f'?v{i+1}')) for i in range(length)),
                 ('?v0', f'?v{length}'))


def edge_facts(edges):
    return tuple(Fact(str(i), 'edge', edge) for i, edge in enumerate(sorted(edges)))


def check_incidence():
    count = 0
    for arity in range(1, 5):
        schema = Schema({'a': 'entity', 'b': 'entity'}, {'relation': ('entity',) * arity})
        for values in itertools.product(schema.entities, repeat=arity):
            facts = (Fact('first', 'relation', values), Fact('second', 'relation', values))
            headers, legs = encode_incidence(schema, facts)
            restored = decode_incidence(schema, headers, tuple(reversed(legs)))
            assert set(restored) == set(facts)
            assert len(legs) == 2 * arity
            count += 1
    return count


def check_query_bounds():
    schema = Schema({'0': 'vertex', '1': 'vertex'}, {'edge': ('vertex', 'vertex')})
    edges = tuple(itertools.product(schema.entities, repeat=2))
    triples = comparisons = reference_comparisons = 0
    for states in itertools.product(range(4), repeat=len(edges)):
        lower = edge_facts({edge for edge, state in zip(edges, states) if state == 3})
        middle = edge_facts({edge for edge, state in zip(edges, states) if state >= 2})
        upper = edge_facts({edge for edge, state in zip(edges, states) if state >= 1})
        for length in (1, 2, 3):
            query = path_query(length)
            answers = [evaluate(schema, facts, query) for facts in (lower, middle, upper)]
            assert answers[0] <= answers[1] <= answers[2]
            for facts, actual in zip((lower, middle, upper), answers):
                assert actual == assignment_answers(schema, facts, query)
                reference_comparisons += 1
            comparisons += 1
        triples += 1
    return {'nested_relation_triples': triples, 'query_bound_checks': comparisons,
            'independent_assignment_comparisons': reference_comparisons}


def check_path_lifting():
    vertices = ('0', '1', '2')
    possible_edges = tuple(itertools.product(vertices, repeat=2))
    fine_paths = tuple(itertools.product(vertices, repeat=3))
    coarse_paths = tuple(itertools.product(('A', 'B'), repeat=3))
    configurations = 0
    for mask in range(1 << len(possible_edges)):
        edges = {edge for i, edge in enumerate(possible_edges) if mask & (1 << i)}
        for labels in itertools.product(('A', 'B'), repeat=3):
            projection = dict(zip(vertices, labels))
            witnesses = projected_witnesses(edges, projection)
            for coarse in coarse_paths:
                reference = {fine for fine in fine_paths
                             if tuple(projection[v] for v in fine) == coarse
                             and (fine[0], fine[1]) in edges and (fine[1], fine[2]) in edges}
                assert lift_path(coarse, witnesses) == reference
                configurations += 1
    return configurations


def run_checks():
    return {'incidence_tuple_cases': check_incidence(),
            **check_query_bounds(), 'path_lifting_configurations': check_path_lifting()}


def main():
    counts = run_checks()
    paths = [PACKAGE / name for name in ('PROTOCOL.md', 'model.py', 'checks.py', 'test_model.py')]
    result = {'status': 'pass', 'kind': 'authored exhaustive finite semantics checks',
              'python': platform.python_version(), 'model_calls': 0,
              'counts': counts,
              'bindings': {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in paths},
              'limits': ['Not extracted program semantics or agent trials',
                         'Independent finite formulations, not external proof certification',
                         'Ground facts and positive conjunctive queries; no general recursion or negation']}
    RESULT.mkdir(parents=True, exist_ok=True)
    (RESULT / 'verification.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
