from Heap import Heap
class PriorityQueue:
    def __init__(self):
        self.heap = Heap()
    def enqueue(self, item, priority):
        self.heap.insert(priority, item)
    def dequeue(self):
        return self.heap.extract_min()
    def isEmpty(self):
        return self.heap.isEmpty()