from Merge_sort import *
from Hashtable import *
from BST import *
from metro_data import *
from station import *
from search_test import *
from statistics import *
from metrograph import *
from FewestStops import fewest_stops
from FastestJourney import fastest_journey, print_journey
from Cost_data import kruskal, min_cost_journey

print(graph)
start = input("Enter starting station: ")
end = input("Enter destination station: ")
print(fewest_stops(start, end))

