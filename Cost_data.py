
from metrograph import graph
from Edge import Edge
from Kruskal import KruskalMST
from BFS import BFS
from BST import BST

COST_PER_MIN: int = 3


def get_cost(travel_time):
    return travel_time * COST_PER_MIN


stations = list(graph.get_nodes())

# Build BST for station search
station_tree = BST()

for station in stations:
    station_tree.put(station, station)


# Build connections
connections = []
done = []

for a in graph.get_nodes():
    for edge in graph.neighbours(a):
        b = edge.get_destination()

        if (b, a) not in done:
            done.append((a, b))
            connections.append((a, b, get_cost(edge.travel_time)))


# Build edges for Kruskal
edges = []

for a, b, cost in connections:
    edges.append(
        Edge(a, b, construction_cost=cost)
    )


kruskal = KruskalMST(stations, edges)


# Build graph from MST edges
class MSTGraph:

    def __init__(self):
        self.adj = {}

    def add_edge(self, edge):
        self.adj.setdefault(edge.src, []).append(edge)

    def neighbours(self, station):
        return self.adj.get(station, [])


mst_graph = MSTGraph()

for e in kruskal.edges():

    mst_graph.add_edge(
        Edge(e.src, e.dest,
             line=e.line,
             construction_cost=e.construction_cost)
    )

    mst_graph.add_edge(
        Edge(e.dest, e.src,
             line=e.line,
             construction_cost=e.construction_cost)
    )


def min_cost_journey(source, destination):

    if source not in mst_graph.adj or destination not in mst_graph.adj:
        return None

    bfs = BFS(mst_graph, source)

    path = bfs.Path_Reconstruction(destination)

    if path is None:
        return None

    total = 0

    for a, b, line, cost in path:
        total += cost

    return path, total


if __name__ == "__main__":

    source = input("Enter Source Station: ").strip()
    destination = input("Enter Destination Station: ").strip()

    result = min_cost_journey(source, destination)

    if result is None:
        print("No path found (check the station names)!")

    else:
        path, total = result

        print("\nPath:")
        print(source, end="")

        for a, b, line, cost in path:
            print(f" -> {b} | {line}: {cost}")

        print("\nTotal Cost:", total)
