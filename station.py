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
stations = {}

# Store all metro lines and their stations
lines = {
    "Line 1": [blue_line_1],
    "Line 2": [red_line_2],
    "Line 3": [green_line_3],
    "Line 3 - Rod El Farag": [line_3_branches["Rod El Farag"]],
    "Line 3 - Cairo University": [line_3_branches["Cairo University"]]
}

# Go through all lines and create station objects
for line, routes in lines.items():
    for route in routes:
        for name in route:
            if name not in stations:
                stations[name] = Station(name)
            # Add the line to the station
            stations[name].add_line(line)
            # Check if the station connects more than one line
            stations[name].is_interchange = len(stations[name].lines) > 1
        stations_list = list(stations.keys())


