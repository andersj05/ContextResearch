"""Behavior indicated by the public issue, incumbent method and dated review."""
import inspect

import networkx as nx
import pytest


def embedding():
    planar, result = nx.check_planarity(nx.cycle_graph(4))
    assert planar
    return result


FLAGS = [(True, False), (False, True), (True, True)]


@pytest.mark.parametrize("reciprocal,as_view", FLAGS)
def test_explicit_rejection(reciprocal, as_view):
    method = embedding().to_undirected
    inspect.signature(method).bind(reciprocal=reciprocal, as_view=as_view)
    with pytest.raises((ValueError, TypeError, NotImplementedError, nx.NetworkXException)):
        method(reciprocal=reciprocal, as_view=as_view)


@pytest.mark.parametrize("kwargs", [{}, {"reciprocal": False, "as_view": False}])
def test_preserve_copy(kwargs):
    graph = embedding()
    graph.graph["metadata"] = ["original"]
    graph.nodes[0]["labels"] = ["start"]
    for _, _, data in graph.edges(data=True):
        data["caller"] = ["edge"]
    copied = graph.to_undirected(**kwargs)
    assert type(copied) is nx.Graph
    assert set(copied) == set(graph) and {frozenset(e) for e in copied.edges} == {frozenset(e) for e in graph.edges}
    assert all(data == {"caller": ["edge"]} for _, _, data in copied.edges(data=True))
    assert copied.nodes[0]["labels"] == ["start"] and copied.graph["metadata"] == ["original"]
    copied.graph["metadata"].append("copy")
    copied.nodes[0]["labels"].append("copy")
    copied[0][1]["caller"].append("copy")
    assert graph.graph["metadata"] == ["original"] and graph.nodes[0]["labels"] == ["start"]
    assert graph[0][1]["caller"] == ["edge"] and graph[1][0]["caller"] == ["edge"]
    assert all({"cw", "ccw"} <= data.keys() for _, _, data in graph.edges(data=True))


def test_ordinary_digraph():
    graph = nx.DiGraph()
    graph.add_edge(0, 1, cw="caller", ccw="also caller")
    assert graph.to_undirected()[0][1] == {"cw": "caller", "ccw": "also caller"}


@pytest.mark.parametrize("reciprocal,as_view", FLAGS)
def test_value_error_diagnostic(reciprocal, as_view):
    with pytest.raises(ValueError):
        embedding().to_undirected(reciprocal=reciprocal, as_view=as_view)
