class UnionFind:
    def __init__(self, stations):
        self.parent = {}
        for s in stations:
            self.parent[s] = s
    def find(self, x):
        while self.parent[x] != x:
            x = self.parent[x]
        return x
    def connected(self, a, b):
        return self.find(a) == self.find(b)
    def union(self, a, b):
        self.parent[self.find(a)] = self.find(b)
