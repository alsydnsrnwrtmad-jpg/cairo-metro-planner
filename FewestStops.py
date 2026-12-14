from BFS import BFS
from metrograph import graph
def fewest_stops(start, end):
    if not graph.has_node(start) or not graph.has_node(end):
        return None

    bfs = BFS(graph, start)
    path = bfs.Path_Reconstruction(end)

    return path
if __name__ == "__main__":
    start = input("Enter starting station: ")
    end = input("Enter destination station: ")
    print(fewest_stops(start, end))


