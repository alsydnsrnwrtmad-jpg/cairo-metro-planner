
class Node:
    def __init__(self, name):
        self.name = name
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
    def insert(self, name):
        new_node = Node(name)
        if self.root is None:
            self.root = new_node
            return
        current = self.root

        while True:
            if name.lower() < current.name.lower():
                if current.left is None:
                    current.left = new_node
                    return
                current = current.left
            elif name.lower() > current.name.lower():
                if current.right is None:
                    current.right = new_node
                    return
                current = current.right
            else:
                return
            
    def search(self, name):
        current = self.root
        while current is not None:
            if name.lower() == current.name.lower():
                return current
            elif name.lower() < current.name.lower():
                current = current.left

            else:
                current = current.right
