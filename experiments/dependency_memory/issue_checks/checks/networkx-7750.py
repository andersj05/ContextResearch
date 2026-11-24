# The report asks to strip rotation metadata. Preserve edges and a payload
# that agrees in both directions, so the choice of half-edge is immaterial.
import networkx as nx

graph = nx.cycle_graph(4)
_, embedding = nx.check_planarity(graph)
for u, v in embedding.edges():
    embedding[u][v]["weight"] = 10 + u + v
converted = embedding.to_undirected()
observed = {frozenset((u, v)): data.get("weight") for u, v, data in converted.edges(data=True)}
assert observed == {frozenset((u, v)): 10 + u + v for u, v in graph.edges()}
