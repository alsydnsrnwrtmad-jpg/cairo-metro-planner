
from Dijkstra_lowTim import Dijkstra
from metrograph import graph
def fastest_journey(start, end):
    if not graph.has_node(start) or not graph.has_node(end):
        return None
    dijkstra = Dijkstra(graph, start)
    path = dijkstra.Path_Reconstruction(end)
    if path is None:
        return None
    return path, dijkstra.total_time(end)
def print_journey(result):
    if result is None:
        print("No journey found (check the station names).")
        return
    path, total = result
    if not path:
        print("You are already at your destination. Total time: 0 min")
        return
    current_line = None
    for src, dest, line, t in path:
        if current_line is not None and line.split(" - ")[0] != current_line.split(" - ")[0]:
            print(f"   >> Transfer at {src}: {current_line} -> {line}")
        print(f"{src} -> {dest}  ({line}, {t} min)")
        current_line = line
    print(f"Total time (travel + transfers): {total} min")
if __name__ == "__main__":
    start = input("Enter starting station: ").strip()
    end = input("Enter destination station: ").strip()
    print_journey(fastest_journey(start, end))
