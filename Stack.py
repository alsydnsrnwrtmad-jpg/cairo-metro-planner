class Stack:
  def __init__(self):
    self.stack = []

  def push(self, element):
    self.stack.append(element)

  def pop(self):
    if self.isEmpty():
      return "Stack is empty"
    return self.stack.pop()

  def isEmpty(self):
    return len(self.stack) == 0

  def size(self):
    return len(self.stack)