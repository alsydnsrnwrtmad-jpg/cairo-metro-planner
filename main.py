from BST import BST
from Hashtable import Hashtable
from Merge_sort import Merge_sort
from metro_data import *
from station import Station
stations = {}
lines = {
    "Line 1": [blue_line_1],
    "Line 2": [red_line_2],
    "Line 3": [green_line_3],
    "Line 3 - Rod El Farag": [line_3_branches["Rod El Farag"]],
    "Line 3 - Cairo University": [line_3_branches["Cairo University"]]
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
hash_obj=Hashtable()
for i in stations_list:
    hash_obj.add(i)
hash_obj.display()
print(hash_obj.search("Cairo University"))

#for binary search tree
bst=BST()
# for i in stations_list:
#     bst.insert(i)
# print(bst.search("maadi").name)
# for merge sort
merge_sort=Merge_sort()
# sorted_stations = merge_sort.merge_algo(stations_list)
# for name in sorted_stations:
#     print(name)
