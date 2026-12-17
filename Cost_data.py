import metro_data
from times import times
from metrograph import graph
from Edge import Edge
from Kruskal import KruskalMST
from BST import bst as station_tree
from station import Station, stations
COST_PER_MIN: int = 1
def get_cost(travel_time):
    return travel_time * COST_PER_MIN
def network_mst():
    """Kruskal MST of the whole network (cost = travel time)."""
    edges = []
    done = []
    for a in graph.get_nodes():
        for edge in graph.neighbours(a):
            b = edge.get_destination()
            if (b, a) not in done:
                done.append((a, b))
                edges.append(Edge(a, b, edge.line, edge.travel_time, get_cost(edge.travel_time)))
    return KruskalMST(list(graph.get_nodes()), edges)

kruskal = network_mst()
#--------------------run add new station----------------------------------------------------------------------------
if __name__ == "__main__":
    line = input("Select line (L1, L2, L3): ").upper()
    if line == "L1":
            direction = input("Direction (Helwan / New El Marg): ")
            if direction in ("Helwan", "New El Marg"):
                target_list = metro_data.blue_line_1
            else:
                print("Invalid direction")
                target_list = None
    elif line == "L2":
            direction = input("Direction (Shubra El Kheima / El Mounib): ")
            if direction in ("Shubra El Kheima", "El Mounib"):
                target_list = metro_data.red_line_2
            else:
                print("Invalid direction")
                target_list = None
    elif line == "L3":
            direction = input(
                "Choose (Main Route / Rod El Farag / Cairo University): "
            )
            if direction == "Main Route":
                target_list = metro_data.green_line_3
            elif direction == "Rod El Farag":
                target_list = metro_data.line_3_branches["Rod El Farag"]
            elif direction == "Cairo University":
                target_list = metro_data.line_3_branches["Cairo University"]
            else:
                print("Invalid direction")
                target_list = None
    else:
            print("Invalid line")
            target_list = None
    if target_list is not None:
            station = input("Enter new station: ")
            if station not in graph.get_nodes():
                if line == "L1":
                    line_name = "Line 1"
                elif line == "L2":
                    line_name = "Line 2"
                elif direction == "Main Route":
                    line_name = "Line 3"
                elif direction == "Rod El Farag":
                    line_name = "Line 3 - Rod El Farag"
                else:
                    line_name = "Line 3 - Cairo University"
                # Determine where to add the station
                if direction == "Helwan" or direction == "Shubra El Kheima":
                    at_start = True
                    neighbour = target_list[0]
                else:
                    at_start = False
                    neighbour = target_list[-1]
                travel_time = int(input(
            f"Enter travel time between {neighbour} and {station}: "
        ))
                # Add the station to the line list
                if at_start:
                    target_list.insert(0, station)
                    times.travel_times[line_name][(station, neighbour)] = travel_time
                    new_edge = Edge(
                        station, neighbour, line_name,
                        travel_time, get_cost(travel_time)
                    )

                else:
                    target_list.append(station)

                    times.travel_times[line_name][(neighbour, station)] = travel_time

                    new_edge = Edge(
                        neighbour, station, line_name,
                        travel_time, get_cost(travel_time)
                    )
                # Update the main graph and recompute its MST
                old_total = kruskal.total_cost()
                graph.add_node(station)
                graph.add_edge(new_edge)
            # -----------------------------------------------
                new_station = Station(station)
                new_station.add_line(line_name)
                new_station.is_interchange = False
                stations[station] = new_station
                station_tree.put(station, new_station)
            #------------------------------------------------
                kruskal = network_mst()
                print("Station added successfully!")
                print("\n===== NETWORK MST =====")
                print("Total Cost before:", old_total)
                print("Total Cost after :", kruskal.total_cost())
            else:
                print("Station already exists!")