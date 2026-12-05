from BST import BST
from Hashtable import Hashtable
from Merge_sort import Merge_sort
from metro_data import *
from station import Station
import station
stations = {}
lines = {
    "Line 1": [blue_line_1],
    "Line 2": [red_line_2],
    "Line 3": [green_line_3] + list(line_3_branches.values())
}
for line,node in lines.items():
    for route in node:
        for i in route:
            if i not in stations:
                stations[i] = Station(i)
            stations[i].add_line(line)
            stations[i].is_interchange = True if len(stations[i].lines) > 1 else False

stations_list = list(stations.keys())

# for hashtable
hash_obj = Hashtable()

for station_obj in stations.values():
    hash_obj.add(station_obj)
hash_obj.display()
bst=BST()
for i in stations_list:
    bst.insert(i)
# fot test searching
# print(bst.search("maadi").name)
# for merge sort
merge_sort=Merge_sort()
sorted_stations = merge_sort.merge_algo(stations_list)
# for printing the sorted stations alphabetically
# for name in sorted_stations:
#     print(name)
