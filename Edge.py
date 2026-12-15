
class Edge:
    def __init__(self, src, dest,line=None,travel_time=None,construction_cost=None):
        
        self.src = src
        self.dest = dest
        self.line = line
        self.travel_time = travel_time
        self.construction_cost = construction_cost

    def get_source(self):
        return self.src

    def get_destination(self):
        return self.dest

    def __str__(self):
        return f"{self.src} -> {self.dest} ({self.line})"

