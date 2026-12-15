
# ==========================================
# 1. IMPORTS - Import required classes and functions
# ==========================================

from BST import BST
from Hashtable import Hashtable
from Merge_sort import Merge_sort
from metro_data import *
from station import Station
from FewestStops import fewest_stops
from FastestJourney import fastest_journey, print_journey
from Cost_data import kruskal, min_cost_journey


# ==========================================
# 2. CREATE STATIONS - Create stations and connect them to metro lines
# ==========================================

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

            # Create the station if it does not exist
            if name not in stations:
                stations[name] = Station(name)

            # Add the line to the station
            stations[name].add_line(line)

            # Check if the station connects more than one line
            stations[name].is_interchange = len(stations[name].lines) > 1


# ==========================================
# 3. STATIONS LIST - Get all station names
# ==========================================

stations_list = list(stations.keys())


# ==========================================
# 4. HASH TABLE - Store stations for searching
# ==========================================

hash_obj = Hashtable()

for name in stations_list:
    hash_obj.add(stations[name])


# ==========================================
# 5. BINARY SEARCH TREE - Store station names
# ==========================================

bst = BST()

for name in stations_list:
    bst.insert(name)


# ==========================================
# 6. MERGE SORT - Prepare sorting algorithm
# ==========================================

merge_sort = Merge_sort()


# ==========================================
# 7. NAME LOOKUP - Make station search case-insensitive
# ==========================================

name_lookup = {
    name.lower(): name for name in stations_list
}


# ==========================================
# 8. ASK STATION - Get a valid station name from the user
# ==========================================

def ask_station(prompt):

    name = input(prompt).strip()

    # Find the real station name
    real_name = name_lookup.get(name.lower())

    if real_name is None:
        print("Station not found. Use option 5 to search or 6 to list stations.")

    return real_name


# ==========================================
# 9. FEWEST STOPS - Find the journey with the fewest stations
# ==========================================

def show_fewest_stops():

    # Get starting and destination stations
    start = ask_station("Enter starting station: ")
    if start is None:
        return

    end = ask_station("Enter destination station: ")
    if end is None:
        return

    # Calculate the journey
    path = fewest_stops(start, end)

    # Check the result
    if path is None:
        print("No journey found.")
        return

    if not path:
        print("You are already at your destination. Stops: 0")
        return

    # Display the journey and line changes
    current_line = None

    for source, destination, line, cost in path:

        # Check if the passenger needs to change lines
        if current_line is not None:
            if line.split(" - ")[0] != current_line.split(" - ")[0]:
                print(f"Change at {source}: {current_line} -> {line}")

        print(f"{source} -> {destination} ({line})")

        current_line = line

    # Display total number of stops
    print("Number of stops:", len(path))


# ==========================================
# 10. FASTEST JOURNEY - Find the journey with the shortest time
# ==========================================

def show_fastest_journey():

    start = ask_station("Enter starting station: ")
    if start is None:
        return

    end = ask_station("Enter destination station: ")
    if end is None:
        return

    # Calculate and display the fastest journey
    result = fastest_journey(start, end)
    print_journey(result)


# ==========================================
# 11. METRO STATISTICS - Display information about the metro network
# ==========================================

def show_statistics():

    print("\n=== Metro Statistics ===")

    # Display total number of stations
    print("Total stations:", len(stations))

    # Get all interchange stations
    interchanges = [
        name for name in stations_list
        if stations[name].is_interchange
    ]

    print("Total interchange stations:", len(interchanges))

    # Count stations in each main line
    print("\nStations per line:")

    for family in ["Line 1", "Line 2", "Line 3"]:

        count = 0

        for name in stations_list:
            for line in stations[name].lines:

                # Ignore branch names and compare main line names
                if line.split(" - ")[0] == family:
                    count += 1
                    break

        print(f"{family}: {count}")

    # Sort and display interchange stations
    print("\nInterchange stations:")

    sorted_interchanges = merge_sort.merge_algo(interchanges)

    for name in sorted_interchanges:
        print(f"{name}: {', '.join(stations[name].lines)}")


# ==========================================
# 12. MINIMUM CONNECTION COST - Calculate MST using Kruskal
# ==========================================

def show_mst_cost():

    # Display the minimum cost of connecting the whole network
    print(
        "\nMinimum cost to connect the whole network (MST):",
        kruskal.total_cost()
    )

    # Ask if the user wants a journey between two stations
    answer = input(
        "Show the cheapest connection between two stations? (y/n): "
    ).strip().lower()

    if answer != "y":
        return

    # Get source and destination
    source = ask_station("Enter Source Station: ")
    if source is None:
        return

    destination = ask_station("Enter Destination Station: ")
    if destination is None:
        return

    # Find the cheapest path inside the MST
    result = min_cost_journey(source, destination)

    if result is None:
        print("No path found in the MST.")
        return

    # Get path and total cost
    path, total = result

    # Display the path
    print("\nPath:")
    print(source, end="")

    for a, b, line, cost in path:
        print(f" -> {b} ({cost})", end="")

    print("\nTotal cost:", total)


# ==========================================
# 13. SEARCH STATION - Search using Hash Table and BST
# ==========================================

def search_station():

    name = input("Enter station name: ").strip()

    # Search using Hash Table
    print("\n[Hash Table]")

    if hash_obj.search(name) is None:
        print("Not found.")
    else:
        print("Found.")

    # Search using Binary Search Tree
    print("[BST]")

    node = bst.search(name)

    if node:
        print("Found:", node.name)
    else:
        print("Not found.")


# ==========================================
# 14. SORT STATIONS - Display all stations alphabetically
# ==========================================

def list_stations_sorted():

    # Sort a copy of the station list using Merge Sort
    sorted_stations = merge_sort.merge_algo(stations_list.copy())

    # Display stations with numbers
    for number, name in enumerate(sorted_stations, 1):
        print(f"{number:>3}. {name}")


# ==========================================
# 15. MAIN MENU - Display options and handle user choices
# ==========================================

def menu():

    while True:

        print("\n===== Cairo Metro Journey Planner =====")
        print("1. Fewest Stops")
        print("2. Fastest Journey (travel + transfer time)")
        print("3. Metro Statistics")
        print("4. Minimum Connection Cost (MST)")
        print("5. Search for a station")
        print("6. List all stations (sorted)")
        print("0. Exit")

        choice = input("Choose: ").strip()

        # Call the function based on user's choice
        if choice == "1":
            show_fewest_stops()

        elif choice == "2":
            show_fastest_journey()

        elif choice == "3":
            show_statistics()

        elif choice == "4":
            show_mst_cost()

        elif choice == "5":
            search_station()

        elif choice == "6":
            list_stations_sorted()

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid choice, try again.")


# ==========================================
# 16. PROGRAM START - Run the menu
# ==========================================

if __name__ == "__main__":
    menu()
