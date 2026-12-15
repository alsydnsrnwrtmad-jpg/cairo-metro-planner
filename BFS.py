
from Queue import Queue

class BFS:
    def __init__(self, graph, src):
        self.marked = []
        self.edgeTo = {}
        self.start = src

        self.bfs(graph, src)

    def bfs(self, graph, src):
        queue = Queue()

        queue.enqueue(src)
        self.marked.append(src)

        while not queue.isEmpty():
            current = queue.dequeue()

            for edge in graph.neighbours(current):
                next_station = edge.get_destination()

                if next_station not in self.marked:
                    self.marked.append(next_station)
                    self.edgeTo[next_station] = (current, edge.line,edge.construction_cost)
                    queue.enqueue(next_station)

    def Path_Reconstruction(self, end):
        if end not in self.marked:
            return None

        path = []
        current = end

        while current != self.start:
            previous_station, line, cost = self.edgeTo[current]

            path.append((previous_station, current, line, cost))

            current = previous_station

        path.reverse()

        return path
