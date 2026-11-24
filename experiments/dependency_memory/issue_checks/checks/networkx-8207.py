# Reverse the reported deletion. Insertion costs one per vertex and loop.
import networkx as nx

target = nx.MultiDiGraph()
target.add_edges_from([(0, 0), (0, 0)])
assert nx.graph_edit_distance(nx.MultiDiGraph(), target) == 3
