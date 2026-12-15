
from station import stations, stations_list
from metro_data import (
    blue_line_1,
    red_line_2,
    green_line_3,
    line_3_branches
)
import pandas as pd


def get_stations():
    return stations


def get_statistics():
    df = pd.DataFrame([
        {
            "Station Name": name,
            "Lines": ", ".join(station.lines),
            "Is Interchange": station.is_interchange
        }
        for name, station in stations.items()
    ])

    interchange_df = df[df["Is Interchange"] == True][
        ["Station Name", "Lines"]
    ]

    return {
        "df": df,
        "total_stations": len(stations_list),
        "total_interchanges": len(interchange_df),
        "line_1": len(blue_line_1),
        "line_2": len(red_line_2),
        "line_3": len(green_line_3),
        "rod_el_farag": len(line_3_branches["Rod El Farag"]),
        "cairo_university": len(line_3_branches["Cairo University"]),
        "interchange_df": interchange_df
    }


if __name__ == "__main__":
    stats = get_statistics()

    print(stats["df"].head())
    print("\nTotal Stations:", stats["total_stations"])
    print("\nTotal Interchange Stations:", stats["total_interchanges"])
    print("Total stations in line 1:", stats["line_1"])
    print("Total stations in line 2:", stats["line_2"])
    print("Total stations in line 3:", stats["line_3"])
    print("Total stations in Rod El Farag:", stats["rod_el_farag"])
    print("Total stations in Cairo University:", stats["cairo_university"])
