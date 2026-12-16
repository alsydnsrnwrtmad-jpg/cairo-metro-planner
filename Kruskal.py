from Queue import Queue
from UnionFind_Acycles import UnionFind
from PriorityQueue import PriorityQueue
class KruskalMST:
    def __init__(abc, stations, edges):
        abc.mst = Queue()
        pq = PriorityQueue()
        for e in edges:
            pq.enqueue(e, e.construction_cost)
        uf = UnionFind(stations)
        while not pq.isEmpty() and abc.mst.size() < len(stations) - 1:
            cost, e = pq.dequeue()
            v = e.get_source()
            w = e.get_destination()
            if not uf.connected(v, w):
                uf.union(v, w)
                abc.mst.enqueue(e)
    def edges(abc):
        return abc.mst.queue
    def total_cost(abc):
        total = 0
        for e in abc.mst.queue:
            total += e.construction_cost
        return total
