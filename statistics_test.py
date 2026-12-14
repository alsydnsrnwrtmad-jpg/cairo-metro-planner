##Metro Statistics
from main import stations, stations_list, hash_obj, bst, merge_sort
from metro_data import *
import pandas as pd
# this is dataframe to show you the stations and their lines and
#  if they are interchange or not
df = pd.DataFrame([
    {
        "Station Name": name,
        "Lines": ", ".join(station.lines),
        "Is Interchange": station.is_interchange
    }
    for name, station in stations.items()
])
print(df.head(20))
print("\nTotal Stations:", len(stations))
print(df[df["Is Interchange"] == True])
print("\nTotal Interchange Stations:", len(df[df["Is Interchange"] == True]))
print("Total stations in line 1:", len(blue_line_1))
print("Total stations in line 2:", len(red_line_2))
print("Total stations in line 3:", len(green_line_3))
# Hashtable
assert hash_obj.search("Maadi") is not None
assert hash_obj.search("Cairo University") is not None
assert hash_obj.search("Fake Station") is None

# BST
##Metro Statistics
from main import stations, stations_list, hash_obj, bst, merge_sort
from metro_data import *
import pandas as pd
# this is dataframe to show you the stations and their lines and
#  if they are interchange or not
df = pd.DataFrame([
    {
        "Station Name": name,
        "Lines": ", ".join(station.lines),
        "Is Interchange": station.is_interchange
    }
    for name, station in stations.items()
])
print(df.head(20))
print("\nTotal Stations:", len(stations))
print(df[df["Is Interchange"] == True])
print("\nTotal Interchange Stations:", len(df[df["Is Interchange"] == True]))
print("Total stations in line 1:", len(blue_line_1))
print("Total stations in line 2:", len(red_line_2))
print("Total stations in line 3:", len(green_line_3))
# Hashtable
assert hash_obj.search("Maadi") is not None
assert hash_obj.search("Cairo University") is not None
assert hash_obj.search("Fake Station") is None

# BST
result = bst.get("Maadi")

if result:
    print("Station Found!")
    print("Name:", result.name)
    print("Lines:", result.lines)
    print("Interchange:", result.is_interchange)
else:
    print("Station Not Found")


# Merge Sort
### test the merge sort algorithm by comparing the result with Python's built-in sorted function
test_list = stations_list.copy()

result = merge_sort.merge_algo(test_list)

assert result == sorted(stations_list, key=str.lower)

# Merge Sort
### test the merge sort algorithm by comparing the result with Python's built-in sorted function
test_list = stations_list.copy()

result = merge_sort.merge_algo(test_list)

assert result == sorted(stations_list, key=str.lower)
