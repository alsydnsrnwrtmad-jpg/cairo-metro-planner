
from station import *

class Hashtable:

    def __init__(self):
        self.size = 199
        self.array = [None] * self.size

    def hash_function(self, station_name):
        hash_value = 0

        for char in station_name.lower():
            hash_value = (hash_value * 31 + ord(char)) % self.size

        return hash_value

    # Quadratic Probing
    def add(self, station):
        index = self.hash_function(station.name)

        for i in range(self.size):
            new_index = (index + i**2) % self.size

            if self.array[new_index] is None:
                self.array[new_index] = station
                return new_index

            if self.array[new_index].name.lower() == station.name.lower():
                return new_index

        return -1

    # Display all stations
    def display(self):
        print("-" * 85)
        print(f"{'Index':<10} {'Station Name':<25} {'Lines':<30} {'Interchange'}")
        print("-" * 85)

        for index, station in enumerate(self.array):
            if station is not None:
                lines = ", ".join(station.lines)

                print(
                    f"{index:<10} "
                    f"{station.name:<25} "
                    f"{lines:<30} "
                    f"{station.is_interchange}"
                )

        print("-" * 85)

    # Search using Quadratic Probing
    def search(self, station_name):
        index = self.hash_function(station_name)

        for i in range(self.size):
            new_index = (index + i**2) % self.size

            station = self.array[new_index]

            if station is None:
                print("Station not found!")
                return None

            if station.name.lower() == station_name.lower():
                print("-" * 50)
                print("Station Name:", station.name)
                print("Number of Lines:", len(station.lines))
                print("Lines:", ", ".join(station.lines))
                print("Interchange:", "Yes" if station.is_interchange else "No")
                print("-" * 50)

                return station

        print("Station not found!")
        return None


hash_obj = Hashtable()
for name in stations_list:
    hash_obj.add(stations[name])


