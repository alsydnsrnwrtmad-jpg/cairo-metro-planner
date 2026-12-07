
from metro_data import *
from station import Station
from Graph import Graph
from Edge import Edge
from times import times

stations = {}
lines = {
    "Line 1": [blue_line_1],
    "Line 2": [red_line_2],
    "Line 3": [green_line_3],
    "Line 3 - Rod El Farag": [line_3_branches["Rod El Farag"]],
    "Line 3 - Cairo University": [line_3_branches["Cairo University"]]
}

graph = Graph()

# Add all stations as Nodes
for line_name, routes in lines.items():
    for route in routes:
        for station in route:
            graph.add_node(station)


for line_name, routes in lines.items():
    for route in routes:
        for i in range(len(route) - 1):

            src = route[i]
            dest = route[i + 1]

            travel_time = times.travel_times[line_name][(src, dest)]

            construction_cost = None

            edge = Edge(
                src,
                dest,
                line_name,
                travel_time,
                construction_cost
            )

            graph.add_edge(edge)


if __name__ == "__main__":
    print(graph)
