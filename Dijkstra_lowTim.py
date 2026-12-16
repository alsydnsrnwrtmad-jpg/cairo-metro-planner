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
