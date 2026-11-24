# The December 1 reviewer scoped the removal to planar embeddings.
import networkx as nx

directed = nx.DiGraph()
directed.add_edge(0, 1, cw="owned by the caller", ccw="also user data")
converted = directed.to_undirected()
assert converted[0][1] == {"cw": "owned by the caller", "ccw": "also user data"}
