"""A finite semantics core, not a source extractor or runtime analysis.

Variables in query terms start with '?'; entity IDs must not start with '?'.
Facts have distinct evidence IDs even when their relation tuples coincide.
"""
from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class Fact:
    identifier: str
    relation: str
    arguments: tuple[str, ...]


@dataclass(frozen=True)
class Atom:
    relation: str
    terms: tuple[str, ...]


@dataclass(frozen=True)
class Query:
    atoms: tuple[Atom, ...]
    output: tuple[str, ...]


@dataclass(frozen=True)
class Schema:
    entities: Mapping[str, str]
    relations: Mapping[str, tuple[str, ...]]

    def validate(self, facts: Sequence[Fact]) -> None:
        if any(not identifier or identifier.startswith('?') for identifier in self.entities):
            raise ValueError('Entity IDs must be nonempty constants')
        ids = set()
        for fact in facts:
            if not fact.identifier or fact.identifier in ids:
                raise ValueError('Assertion IDs must be nonempty and unique')
            ids.add(fact.identifier)
            signature = self.relations.get(fact.relation)
            if signature is None or len(signature) != len(fact.arguments):
                raise ValueError('Unknown relation or wrong arity')
            for argument, expected in zip(fact.arguments, signature):
                if self.entities.get(argument) != expected:
                    raise ValueError('Unknown entity or incorrect argument type')

    def validate_query(self, query: Query) -> None:
        variable_types = {}
        for atom in query.atoms:
            signature = self.relations.get(atom.relation)
            if signature is None or len(signature) != len(atom.terms):
                raise ValueError('Unknown query relation or wrong arity')
            for term, expected in zip(atom.terms, signature):
                if term.startswith('?'):
                    if term in variable_types and variable_types[term] != expected:
                        raise ValueError('Variable occurs in incompatible types')
                    variable_types[term] = expected
                elif self.entities.get(term) != expected:
                    raise ValueError('Query constant is unknown or has wrong type')
        for term in query.output:
            if term.startswith('?') and term not in variable_types:
                raise ValueError('Unbound output variable')
            if not term.startswith('?') and term not in self.entities:
                raise ValueError('Unknown output constant')


def encode_incidence(schema: Schema, facts: Sequence[Fact]):
    schema.validate(facts)
    headers = {fact.identifier: fact.relation for fact in facts}
    legs = tuple((fact.identifier, position, value)
                 for fact in facts for position, value in enumerate(fact.arguments))
    return headers, legs


def decode_incidence(schema: Schema, headers, legs) -> tuple[Fact, ...]:
    positions = {identifier: {} for identifier in headers}
    for identifier, position, value in legs:
        if identifier not in headers or type(position) is not int or position < 0:
            raise ValueError('Invalid incidence endpoint or position')
        if position in positions[identifier]:
            raise ValueError('Multiple incidences for one argument position')
        positions[identifier][position] = value
    facts = []
    for identifier, relation in headers.items():
        signature = schema.relations.get(relation)
        if signature is None or set(positions[identifier]) != set(range(len(signature))):
            raise ValueError('Unknown relation or incomplete argument positions')
        facts.append(Fact(identifier, relation, tuple(positions[identifier][i]
                                                    for i in range(len(signature)))))
    schema.validate(facts)
    return tuple(facts)


def query_lineage(schema: Schema, facts: Sequence[Fact], query: Query):
    """Return answer -> alternative premise sets for a positive conjunction.

    Alternative supports implement Boolean OR; each support is a conjunction.
    Reusing a premise is idempotent. These are not independent probabilities.
    """
    schema.validate(facts)
    schema.validate_query(query)
    by_relation = {relation: [] for relation in schema.relations}
    for fact in facts:
        by_relation[fact.relation].append(fact)
    frontier = [({}, frozenset())]
    for atom in query.atoms:
        following = []
        for binding, premises in frontier:
            for fact in by_relation[atom.relation]:
                extended = dict(binding)
                for term, value in zip(atom.terms, fact.arguments):
                    if term.startswith('?'):
                        if term in extended and extended[term] != value:
                            break
                        extended[term] = value
                    elif term != value:
                        break
                else:
                    following.append((extended, premises | {fact.identifier}))
        frontier = following
    answers = {}
    for binding, premises in frontier:
        value = tuple(binding[term] if term.startswith('?') else term for term in query.output)
        answers.setdefault(value, set()).add(premises)
    return answers


def evaluate(schema: Schema, facts: Sequence[Fact], query: Query):
    return set(query_lineage(schema, facts, query))


def world_answers(schema: Schema, worlds: Mapping[str, Sequence[Fact]], query: Query):
    if not worlds:
        raise ValueError('Empty admissible-world set must be diagnosed, not queried')
    answers = [evaluate(schema, facts, query) for facts in worlds.values()]
    return set.intersection(*answers), set.union(*answers)


def relation_interval(worlds: Mapping[str, Sequence[Fact]]):
    """Ground-atom intersection/union; does not preserve all correlations."""
    if not worlds:
        raise ValueError('Empty admissible-world set')
    rows = [{(f.relation, f.arguments) for f in facts} for facts in worlds.values()]
    def materialize(atoms, prefix):
        return tuple(Fact(prefix + str(i), relation, arguments)
                     for i, (relation, arguments) in enumerate(sorted(atoms)))
    return materialize(set.intersection(*rows), 'lower'), materialize(set.union(*rows), 'upper')


def projected_witnesses(edges, projection):
    witnesses = {}
    for source, target in edges:
        coarse = (projection[source], projection[target])
        witnesses.setdefault(coarse, set()).add((source, target))
    return witnesses


def lift_path(coarse_path, witnesses):
    """Return complete fine paths realizing a nonempty coarse edge sequence."""
    if len(coarse_path) < 2:
        raise ValueError('At least one coarse edge is required')
    frontier = {tuple(edge) for edge in witnesses.get(tuple(coarse_path[:2]), ())}
    for i in range(1, len(coarse_path) - 1):
        arcs = witnesses.get((coarse_path[i], coarse_path[i+1]), ())
        frontier = {path + (target,) for path in frontier
                    for source, target in arcs if source == path[-1]}
    return frontier
