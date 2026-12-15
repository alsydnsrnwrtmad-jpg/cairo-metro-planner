from PriorityQueue import PriorityQueue
from times import times
# ==================================
# 2. DIJKSTRA CLASS - Find the fastest journey
# ==================================

class Dijkstra:

    def __init__(self, graph, src):
        self.graph = graph
        self.start = src

        # Store the shortest time to each state
        self.distTo = {}

        # Store the previous station and edge
        self.edgeTo = {}

        # Store the best result for each station
        self.best = {}

        # Start Dijkstra algorithm
        self.dijkstra(graph, src)


    # ==================================
    # 3. GET LINE FAMILY - Get the main line name
    # ==================================

    @staticmethod
    def _family(line):
        return line.split(" - ")[0]


    # ==================================
    # 4. TRANSFER TIME - Calculate line changing time
    # ==================================

    def transfer_time(self, station, from_line, to_line):

        # No transfer time at the starting station
        if from_line is None or from_line == to_line:
            return 0

        # Branches of the same line do not need transfer time
        if self._family(from_line) == self._family(to_line):
            return 0

        # Get transfer times for this station
        table = times.transfer_times.get(station)

        if table is None:
            return None

        return table.get((from_line, to_line))


    # ==================================
    # 5. DIJKSTRA ALGORITHM - Find the shortest travel time
    # ==================================

    def dijkstra(self, graph, src):

        pq = PriorityQueue()

        # Starting state: station and current line
        start_state = (src, None)

        self.distTo[start_state] = 0

        # Add starting station to Priority Queue
        pq.enqueue(start_state, 0)

        while not pq.isEmpty():

            # Get the state with the smallest time
            d, state = pq.dequeue()

            station, line = state

            # Skip old results
            if d > self.distTo[state]:
                continue

            # Save the first best result for this station
            if station not in self.best:
                self.best[station] = (d, state)

            # Check all connected stations
            for edge in graph.neighbours(station):

                # Calculate transfer time
                transfer = self.transfer_time(
                    station, line, edge.line
                )

                if transfer is None:
                    continue

                # Get the next station and its line
                next_state = (edge.get_destination(), edge.line)

                # Calculate total journey time
                new_dist = d + transfer + edge.travel_time

                # Update if we found a shorter time
                if next_state not in self.distTo or new_dist < self.distTo[next_state]:

                    self.distTo[next_state] = new_dist

                    # Save the previous state and edge
                    self.edgeTo[next_state] = (state, edge)

                    # Add the new result to Priority Queue
                    pq.enqueue(next_state, new_dist)


    # ==================================
    # 6. HAS PATH - Check if destination is reachable
    # ==================================

    def has_path_to(self, end):

        return end in self.best


    # ==================================
    # 7. TOTAL TIME - Get the fastest journey time
    # ==================================

    def total_time(self, end):

        if end not in self.best:
            return None

        return self.best[end][0]


    # ==================================
    # 8. PATH RECONSTRUCTION - Rebuild the journey path
    # ==================================

    def Path_Reconstruction(self, end):

        if end not in self.best:
            return None

        path = []

        # Get the best state for the destination
        state = self.best[end][1]

        # Go backwards until reaching the starting station
        while state != (self.start, None):

            previous_state, edge = self.edgeTo[state]

            path.append((
                previous_state[0],
                state[0],
                edge.line,
                edge.travel_time
            ))

            state = previous_state

        # Reverse the path to get the correct order
        path.reverse()

        return path
