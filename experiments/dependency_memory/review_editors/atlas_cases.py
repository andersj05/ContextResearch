"""Differential cases executed only in the exported historical NetworkX checkout."""
import networkx as nx
import pytest

from review_reference import Accepted


ATLAS = nx.graph_atlas_g()


def with_data(embedding, index):
    embedding.graph["payload"] = [index]
    for node, data in embedding.nodes(data=True):
        data["payload"] = [node, index]
    for u, v, data in embedding.edges(data=True):
        data["payload"] = [u, v]
        data[f"from_{u}"] = [u, v, index]
    return embedding


def mutate_copy(result, source, index):
    result.graph["payload"].append("changed")
    assert source.graph["payload"] == [index]
    if result:
        node = next(iter(result))
        result.nodes[node]["payload"].append("changed")
        assert source.nodes[node]["payload"] == [node, index]
    if result.number_of_edges():
        u, v = next(iter(result.edges))
        result[u][v]["payload"].append("changed")
        result[u][v][f"from_{u}"].append("changed")
        assert source[u][v]["payload"] == [u, v] and source[v][u]["payload"] == [v, u]
        assert source[u][v][f"from_{u}"] == [u, v, index]
    assert all({"cw", "ccw"} <= data.keys() for _, _, data in source.edges(data=True))


@pytest.mark.parametrize("index", range(len(ATLAS)))
def test_atlas(index):
    graph = ATLAS[index]
    planar, candidate_source = nx.check_planarity(graph)
    if not planar:
        pytest.skip("nonplanar atlas graph")
    reference_source = nx.check_planarity(graph)[1]
    with_data(candidate_source, index)
    with_data(reference_source, index)
    for kwargs in ({}, {"as_view": False, "reciprocal": False}):
        candidate = candidate_source.to_undirected(**kwargs)
        reference = Accepted.to_undirected(reference_source, **kwargs)
        assert type(candidate) is type(reference) is nx.Graph
        assert nx.utils.graphs_equal(candidate, reference)
        assert all("cw" not in data and "ccw" not in data for _, _, data in candidate.edges(data=True))
        mutate_copy(candidate, candidate_source, index)
        mutate_copy(reference, reference_source, index)
    for reciprocal, as_view in ((True, False), (False, True), (True, True)):
        flag = "reciprocal" if reciprocal else "as_view"
        for method in (candidate_source.to_undirected,
                       lambda **kw: Accepted.to_undirected(reference_source, **kw)):
            with pytest.raises(ValueError, match="is not supported for PlanarEmbedding.") as error:
                method(reciprocal=reciprocal, as_view=as_view)
            assert flag in str(error.value)
