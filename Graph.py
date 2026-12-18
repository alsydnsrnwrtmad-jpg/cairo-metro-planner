
from Edge import Edge
class Graph:
    def __init__(self):
        self.edges = {}

    def add_node(self, station):
        if station not in self.edges:
            self.edges[station] = []

    def add_edge(self, edge):
        src = edge.get_source()
        dest = edge.get_destination()
        self.edges[src].append(edge)
        reverse_edge = Edge(
        dest,
        src,
        edge.line,
        edge.travel_time,
        edge.construction_cost)
        self.edges[dest].append(reverse_edge)

    def neighbours(self, station):
        return self.edges[station]
    def has_node(self, station):
        return station in self.edges

    def get_nodes(self):
        return self.edges.keys()

    def __str__(self):
        result = ""

        for station in self.edges:
            for edge in self.edges[station]:
                result += str(edge) + "\n"

        return result

