"""Check colorings of the actual zero-error games, independently of the rank proof."""

from itertools import combinations

from .finite import partitions
from .timing import linear_rank


def conflict_graph(n, scope, allowed):
    """Connect two possible sources when one reference requires different answers."""
    adjacent = [set() for _ in range(1 << n)]
    for reference in range(1 << n):
        unchanged = [reference ^ d for d in allowed if not (d & scope)]
        changed = [reference ^ d for d in allowed if d & scope]
        for left in unchanged:
            adjacent[left].update(changed)
        for right in changed:
            adjacent[right].update(unchanged)
    return adjacent


def colorings(adjacent, limit):
    """Unrestricted proper colorings with interchangeable color names removed."""
    order = sorted(range(len(adjacent)), key=lambda i: -len(adjacent[i]))
    labels = [-1] * len(order)

    def visit(pos, used):
        if pos == len(order):
            yield tuple(labels)
            return
        vertex = order[pos]
        occupied = {labels[i] for i in adjacent[vertex]}
        for color in range(min(used + 1, limit)):
            if color in occupied:
                continue
            labels[vertex] = color
            yield from visit(pos + 1, max(used, color + 1))
            labels[vertex] = -1

    yield from visit(0, 0)


def coordinate_code(n, scope, edges):
    """Find a coloring of the allowed double changes within the scope."""
    coordinates = [i for i in range(n) if scope & (1 << i)]
    adjacent = [set() for _ in coordinates]
    for i, j in edges:
        if i in coordinates and j in coordinates:
            a, b = coordinates.index(i), coordinates.index(j)
            adjacent[a].add(b)
            adjacent[b].add(a)
    for count in range(len(coordinates) + 1):
        labels = next(colorings(adjacent, count), None)
        if labels is not None:
            words = [0] * n
            for i, color in zip(coordinates, labels):
                words[i] = color + 1
            return count.bit_length(), words
    raise AssertionError("A full coordinate labeling must exist")


def encode_labels(source, labels):
    word = 0
    for i, label in enumerate(labels):
        if source & (1 << i):
            word ^= label
    return word


def scope_rows(scope):
    """The information forced by a saturated two- or three-test scope."""
    coords = [1 << i for i in range(scope.bit_length()) if scope & (1 << i)]
    if len(coords) == 2:
        return coords
    if len(coords) == 3:
        return [coords[0] ^ coords[1], coords[0] ^ coords[2]]
    raise ValueError("The saturated-scope result requires two or three tests")


def audit_children():
    counts = []
    for n in range(1, 5):
        possible_edges = list(combinations(range(n), 2))
        decisions = 0
        games = 0
        for g in range(1 << len(possible_edges)):
            edges = [edge for i, edge in enumerate(possible_edges) if g & (1 << i)]
            allowed = [0] + [1 << i for i in range(n)] + [(1 << i) | (1 << j) for i, j in edges]
            for scope in range(1 << n):
                width, labels = coordinate_code(n, scope, edges)
                adjacent = conflict_graph(n, scope, allowed)
                feasible = next(colorings(adjacent, 1 << width), None)
                if feasible is None or (width and next(colorings(adjacent, 1 << (width - 1)), None) is not None):
                    raise AssertionError("Unrestricted coloring contradicts the fixed-width result")
                for reference in range(1 << n):
                    for change in allowed:
                        changed = encode_labels(reference ^ change, labels) != encode_labels(reference, labels)
                        if changed != bool(change & scope):
                            raise AssertionError("Constructed message misclassified a protected change")
                        decisions += 1
                games += 1
        counts.append(dict(tests=n, graphs=1 << len(possible_edges), games=games, decisions=decisions))
    return counts


def audit_parents():
    counts = []
    for n in range(2, 6):
        scopes = [s for s in range(1 << n) if s.bit_count() in (2, 3)]
        allowed = [d for d in range(1 << n) if d.bit_count() <= 2]
        children = {}
        for scope in scopes:
            options = list(colorings(conflict_graph(n, scope, allowed), 4))
            if len(options) != 1:
                raise AssertionError("Saturated scope does not force a unique four-cell partition")
            children[scope] = options[0]
        # Every family through n=4, then four larger overlapping controls.
        families = ([s for j, s in enumerate(scopes) if subset & (1 << j)]
                    for subset in range(1 << len(scopes))) if n <= 4 else (
                        scopes, [s for s in scopes if s.bit_count() == 3], [7, 28], [3, 28])
        tested = 0
        for family in families:
            profiles = {tuple(children[s][x] for s in family) for x in range(1 << n)}
            rows = [row for scope in family for row in scope_rows(scope)]
            if len(profiles) != 1 << linear_rank(rows):
                raise AssertionError("Common refinement disagrees with the claimed parent size")
            tested += 1
        counts.append(dict(tests=n, unique_scope_partitions=len(children), families=tested))
    return counts


def audit_equal_certificates():
    rows = []
    for size in range(1, 9):
        for bits in (0, 1, 2):
            messages = 1 << bits
            best = best_weight = checked = 0
            for cells in partitions(size, messages):
                # One admissible world gives equality and the other gives
                # inequality at that same reference if its cell is not a singleton.
                unique = [cell.bit_length() for cell in cells if cell.bit_count() == 1]
                best = max(best, len(unique))
                best_weight = max(best_weight, sum(unique))
                checked += 1
            cap = size if size <= messages else messages - 1
            if best != cap or best_weight != sum(range(size - cap + 1, size + 1)):
                raise AssertionError("Equality coverage or weighted optimum differs from the cell bound")
            rows.append(dict(patterns=size, bits=bits, partitions=checked, max_certifiable=best))
    return rows


def build():
    return {"pair_graphs": audit_children(), "two_cut": audit_parents(),
            "unrestricted_equality": audit_equal_certificates()}
