# The December 4 reviewer requested continuing support for as_view.
import networkx as nx

_, embedding = nx.check_planarity(nx.cycle_graph(4))
view = embedding.to_undirected(as_view=True)
embedding.add_node(97)
assert not view.is_directed() and 97 in view
