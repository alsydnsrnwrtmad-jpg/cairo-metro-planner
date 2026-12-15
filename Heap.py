class Heap:
    def __init__(self):
        self.data = []
    def isEmpty(self):
        return len(self.data) == 0
    def insert(self, priority, item):
        self.data.append((priority, item))
        i = len(self.data) - 1
        while i > 0:
            p = (i - 1) // 2
            if self.data[i][0] >= self.data[p][0]:
                break
            temp: tuple = self.data[i]
            self.data[i] = self.data[p]
            self.data[p] = temp
            i = p
    def extract_min(self):
        if self.isEmpty():
            return None
        result = self.data[0]
        last = self.data.pop()
        if self.data:
            self.data[0] = last
            i = 0
            while 2 * i + 1 < len(self.data):
                left = 2 * i + 1
                right = 2 * i + 2
                smallest = i
                if left < len(self.data) and self.data[left][0] < self.data[smallest][0]:
                    smallest = left
                if right < len(self.data) and self.data[right][0] < self.data[smallest][0]:
                    smallest = right
                if smallest == i:
                    break
                temp: tuple = self.data[i]
                self.data[i] = self.data[smallest]
                self.data[smallest] = temp
                i = smallest
        return result
