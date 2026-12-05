
class Station:

    def __init__(self, name):
        self.name = name
        self.lines = []
        self.is_interchange = 0

    def add_line(self, line):
        if line not in self.lines:
            self.lines.append(line)

    def is_interchange(self):
        return len(self.lines) > 1
