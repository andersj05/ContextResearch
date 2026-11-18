"""Named commands and their exact, bounded observations."""

from importlib import import_module
from pathlib import Path
import sys

OPS = {
    "more-itertools": ("chunked", "windowed", "unique_everseen"),
    "toolz": ("partition", "sliding_window", "frequencies"),
    "sortedcontainers": ("sorted_list_range", "sorted_set_slice", "sorted_dict_item"),
}
WORKLOADS = ("repeat", "partial", "new-arguments", "new-release", "new-config", "short", "long")


def commands(project):
    return [[op, n, 0] for op in OPS[project] for n in (5, 50_003)]


def request(project, workload):
    rows = commands(project)
    if workload == "partial":
        return [[op, n, i % 2] for i, (op, n, _) in enumerate(rows)]
    if workload == "new-arguments":
        return [[op, n, 1] for op, n, _ in rows]
    if workload in ("short", "long"):
        return [row for row in rows if row[1] == (5 if workload == "short" else 50_003)]
    return rows


def library(project, root):
    name = project.replace("-", "_")
    sys.path.insert(0, str(root))
    lib = import_module(name)
    if not Path(lib.__file__).resolve().is_relative_to(root.resolve()):
        raise RuntimeError("Target module came from outside the frozen release")
    return lib


def observe(lib, command, offset):
    op, size, variant = command
    data = [(37 * i + offset) % 997 for i in range(size)]
    if op == "chunked":
        try:
            seq = list(lib.chunked(data, 4, strict=bool(variant)))
        except ValueError:
            if not variant or not size % 4:
                raise
            return ["exception", "ValueError"]
        value = [len(seq), seq[-1]]
    elif op == "windowed":
        seq = list(lib.windowed(data, 4, fillvalue=-1, step=1 + variant))
        value = [len(seq), list(seq[-1])]
    elif op == "unique_everseen":
        seq = list(lib.unique_everseen(data, key=(lambda x: x % 13) if variant else None))
        value = [len(seq), seq[-1]]
    elif op == "partition":
        seq = list((lib.partition_all if variant else lib.partition)(4, data))
        value = [len(seq), list(seq[-1])]
    elif op == "sliding_window":
        seq = list(lib.sliding_window(3 + variant, data))
        value = [len(seq), list(seq[-1])]
    elif op == "frequencies":
        freq = lib.frequencies((x % 13 for x in data) if variant else data)
        value = [len(freq), max(freq.values()), sum(freq.values())]
    elif op == "sorted_list_range":
        seq = list(lib.SortedList(data).irange(11, 159, inclusive=(not variant, True)))
        value = [len(seq), sum(seq)]
    elif op == "sorted_set_slice":
        seq = list(lib.SortedSet(data).islice(1, 9, reverse=bool(variant)))
        value = seq
    elif op == "sorted_dict_item":
        mapping = lib.SortedDict((x, i) for i, x in enumerate(data))
        value = list(mapping.peekitem(0 if variant else -1))
    else:
        raise ValueError("Unknown command")
    return ["returned", value]
