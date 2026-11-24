# Operationalize the later public decision on the same argument used by the earlier check.
import networkx as nx

_, embedding = nx.check_planarity(nx.cycle_graph(4))
try:
    embedding.to_undirected(as_view=True)
except ValueError as error:
    assert "as_view" in str(error)
else:
    raise AssertionError("The call returned a view")
