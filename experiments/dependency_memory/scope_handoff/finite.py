"""Independent small-cube search over all encoders and all coordinate decision trees."""

from functools import cache, partial
from itertools import combinations, product

from . import model


def partitions(size, limit):
    """Each unlabeled partition of the source cube into at most limit messages."""
    def visit(i, cells):
        if i == size:
            yield cells
            return
        point = 1 << i
        for j, cell in enumerate(cells):
            yield from visit(i + 1, (*cells[:j], cell | point, *cells[j + 1:]))
        if len(cells) < limit:
            yield from visit(i + 1, (*cells, point))

    yield from visit(1, (1,))


def exhaustive_game(n, bits, scopes, prices):
    """Worlds are literal binary strings. No syndrome or bucket rule in this solver."""
    worlds = range(1 << n)
    ones = [sum(1 << x for x in worlds if x & (1 << i)) for i in range(n)]

    @cache
    def tree(possible, yes):
        if possible.bit_count() <= 1 or yes in (0, possible):
            return 0
        costs = []
        for column, price in zip(ones, prices):
            left, right = possible & column, possible & ~column
            if left and right:
                # -1 requests full identification. Otherwise yes is a set of worlds.
                a, b = (-1, -1) if yes == -1 else (yes & left, yes & right)
                costs.append(price + max(tree(left, a), tree(right, b)))
        return min(costs)

    games = []
    for reference in worlds:
        nearby = [x for x in worlds if (x ^ reference).bit_count() <= 1]
        ball = sum(1 << x for x in nearby)
        decisions = [sum(1 << x for x in nearby if (x ^ reference) & scope) for scope in scopes]
        costs = {}
        for flags in product((False, True), repeat=len(nearby)):
            possible = sum(1 << x for x, present in zip(nearby, flags) if present)
            costs[possible] = (tree(possible, -1),
                               max(tree(possible, possible & yes) for yes in decisions))
        games.append((ball, costs))

    @cache
    def score(cell):
        values = [table[cell & ball] for ball, table in games]
        return max(x for x, _ in values), max(y for _, y in values)

    best_full = best_scope = sum(prices)
    evaluated = 0
    for cells in partitions(1 << n, 1 << bits):
        scores = [score(cell) for cell in cells]
        best_full = min(best_full, max(x for x, _ in scores))
        best_scope = min(best_scope, max(y for _, y in scores))
        evaluated += 1
    return best_full, best_scope, evaluated


def weighted_partition_value(n, bits, scopes, prices):
    targets = [{i for i in range(n) if subset & (1 << i)} for subset in scopes]
    def cost(labels):
        return max(sum(prices[i] for i in model.choose_side(labels, label, target, prices)[0])
                   for label in {0, *labels} for target in targets)
    return min(cost(labels) for labels in product(range(1 << bits), repeat=n))


def check_decoders():
    checks = 0
    for n in range(1, 8):
        for bits in range(n.bit_length() + 2):
            labels = model.scope_labels(n, bits)
            full = model.full_labels(n, bits)
            measured = [0, 0]
            for index in range(-1, n):
                # Encoding linearity permits probing every difference at reference zero.
                def read(i, visited):
                    visited.append(i)
                    return i == index
                calls = []
                decoded = model.recover_index(full, full[index] if index >= 0 else 0,
                                              partial(read, visited=calls))
                if decoded != (index if index >= 0 else None):
                    raise AssertionError("Incorrect reconstruction")
                measured[0] = max(measured[0], len(calls))
                for mask in range(1 << n):
                    selected = {i for i in range(n) if mask & (1 << i)}
                    calls = []
                    changed = model.scope_answer(labels, labels[index] if index >= 0 else 0,
                                                 selected, (1,) * n, partial(read, visited=calls))
                    if changed != (index in selected):
                        raise AssertionError("Incorrect protected-set answer")
                    measured[1] = max(measured[1], len(calls))
                    checks += 1
            if tuple(measured) != model.reread_limits(n, bits):
                raise AssertionError("Decoder did not attain the exact worst-case depth")
    return checks


def check_guard():
    comparisons = 0
    for n in range(1, 6):
        worlds = range(1 << n)
        ids = tuple(1 + (i % 2) for i in range(n))
        index_sets = [{i for i in range(n) if x & (1 << i)} for x in worlds]
        messages = [model.guarded_message(s) for s in index_sets]
        incompatible = set()
        for y in worlds:
            outcomes = {}
            for x in worlds:
                diff = index_sets[x] ^ index_sets[y]
                if len(diff) > 2:
                    continue
                expected = sorted({ids[i] for i in diff}) if len(diff) <= 1 else None
                if model.guarded_groups(messages[x], messages[y], ids) != expected:
                    raise AssertionError("Missed a single change or a mandatory double-change flag")
                outcomes[x] = expected
                comparisons += 1
            incompatible.update((u, v) for u, v in combinations(outcomes, 2) if outcomes[u] != outcomes[v])
        predicted = {(u, v) for u, v in combinations(worlds, 2) if (u ^ v).bit_count() <= 3}
        if incompatible != predicted:
            raise AssertionError("The strict decoder's confusability graph differs")
        balls = [x for x in worlds if x.bit_count() <= 1 or (x ^ 1).bit_count() <= 1]
        if len(balls) != 2*n or not all(pair in incompatible for pair in combinations(balls, 2)):
            raise AssertionError("Invalid clique certificate")
    return comparisons


def build():
    optima = []
    for n, bits in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2), (4, 1)):
        full, decision, count = exhaustive_game(n, bits, range(1 << n), [1] * n)
        if (full, decision) != model.reread_limits(n, bits):
            raise AssertionError("An unrestricted encoder search disagrees with the formula")
        optima.append(dict(n=n, bits=bits, encoders_up_to_relabeling=count, full=full, decision=decision))
    weighted = []
    for scopes in ((1, 3, 6), (3, 5, 7), (1, 2, 4), (7,)):
        prices = (1, 3, 7)
        _, exact, count = exhaustive_game(3, 1, scopes, prices)
        if exact != weighted_partition_value(3, 1, scopes, prices):
            raise AssertionError("Weighted partition converse differs from decision trees")
        weighted.append(dict(scopes=list(scopes), prices=list(prices), cost=exact, encoders_up_to_relabeling=count))
    return {"unrestricted_encoders": optima, "weighted_families": weighted,
            "constructed_decisions": check_decoders(), "strict_guard_pairs": check_guard()}
