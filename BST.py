
from station import *

class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def put(self, key, value):
        new_node = Node(key, value)

        if self.root is None:
            self.root = new_node
            return

        current = self.root

        while True:
            if key.lower() < current.key.lower():
                if current.left is None:
                    current.left = new_node
                    return
                current = current.left

            elif key.lower() > current.key.lower():
                if current.right is None:
                    current.right = new_node
                    return
                current = current.right

            else:
                current.value = value
                return

    def get(self, key):
        current = self.root

        while current is not None:
            if key.lower() == current.key.lower():
                return current.value

            elif key.lower() < current.key.lower():
                current = current.left

            else:
                current = current.right

        return None

    # Search for a station
    def search(self, key):
        station = self.get(key)

        if station is None:
            print("Station not found!")
            return None

        print("-" * 50)
        print("Station Name:", station.name)
        print("Number of Lines:", len(station.lines))
        print("Lines:", ", ".join(station.lines))
        print("Interchange:", "Yes" if station.is_interchange else "No")
        print("-" * 50)

        return station


bst = BST()

for name in stations_list:
    bst.put(name, stations[name])

