from metro_data import *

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


station_id = {}
index = 0

for line in all_lines:
    for station in line:
        if station not in station_id:
            station_id[station] = index
            index += 1
if __name__ == "__main__":
    print(station_id)
