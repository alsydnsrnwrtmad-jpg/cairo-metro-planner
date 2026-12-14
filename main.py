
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

for line, routes in lines.items():
    for route in routes:
        for name in route:
            if name not in stations:
                stations[name] = Station(name)

            stations[name].add_line(line)
            stations[name].is_interchange = len(stations[name].lines) > 1


stations_list = list(stations.keys())


hash_obj = Hashtable()

for name in stations_list:
    hash_obj.add(stations[name])


bst = BST()

for name in stations_list:
    bst.insert(name)


merge_sort = Merge_sort()
