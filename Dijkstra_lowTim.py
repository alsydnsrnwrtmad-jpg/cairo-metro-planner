from PriorityQueue import PriorityQueue
from times import times
class Dijkstra:
    def __init__(self, graph, src):
        self.graph = graph
        self.start = src
        self.edgeTo = {}
        self.distTo = {}
        self.best = {}                 # first (fastest) state reached for each station
        self.pq = PriorityQueue()
        start_state = (src, None)
        self.distTo[start_state] = 0
        self.pq.enqueue(start_state, 0)
        # relax states in order of distance from the source
        while not self.pq.isEmpty():
            current_dist, current_state = self.pq.dequeue()
            if current_dist > self.distTo[current_state]:   # old entry (our PQ has no decreaseKey)
                continue
            current_station = current_state[0]
            if current_station not in self.best:
                self.best[current_station] = (current_dist, current_state)  
            for edge in graph.neighbours(current_station):
                self.relax(current_state, edge)
# ----------------------------
    def relax(self, current_state, edge):
        current_station, current_line = current_state
        transfer = self.transfer_time(current_station, current_line, edge.line)
        if transfer is None:           # this transfer is not allowed
            return
        next_state = (edge.get_destination(), edge.line)
        new_dist = self.distTo[current_state] + transfer + edge.travel_time
        if next_state not in self.distTo or self.distTo[next_state] > new_dist:
            self.distTo[next_state] = new_dist
            self.edgeTo[next_state] = (current_state, edge)
            self.pq.enqueue(next_state, new_dist)   # update PQ (insert again instead of decreaseKey)

    @staticmethod
    def _family(line):
        return line.split(" - ")[0]

    def transfer_time(self, station, from_line, to_line):
        # No transfer time at the starting station
        if from_line is None or from_line == to_line:
            return 0

        # Branches of the same line do not need transfer time
        if self._family(from_line) == self._family(to_line):
            return 0

        table = times.transfer_times.get(station)
        if table is None:
            return None
        return table.get((from_line, to_line))

    def total_time(self, end):
        if end not in self.best:
            return None
        return self.best[end][0]
#-------------

    def Path_Reconstruction(self, end):
        if end not in self.best:
            return None
        path = []
        state = self.best[end][1]
        # Go backwards until reaching the starting station
        while state != (self.start, None):
            previous_state, edge = self.edgeTo[state]
            path.append((previous_state[0], state[0], edge.line, edge.travel_time))
            state = previous_state

        path.reverse()
        return path

