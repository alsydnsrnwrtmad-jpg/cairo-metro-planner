# Cairo Metro Journey Planner

ELE331 Data Structures & Algorithms course project.
Benha University, Faculty of Engineering at Shoubra, Academic Year 2026/2027.
Supervised by Dr. Abdelhamid Attaby.

## Overview

A Python application that helps users plan journeys across the Cairo Metro network. Stations, lines and connections are represented as graphs, and the data structures and algorithms of the course are used to find routes and analyze the network. All of them are written by us from scratch.

The project has a **Streamlit web interface** (`app.py`) and a command-line version (`main.py`). The interface is only a presentation layer: it calls the project's own algorithms and data structures and does not reimplement them. NetworkX is used in the interface only to compute coordinates for drawing the network map.

## Live Demo

Try the deployed version of Cairo Metro Journey Planner:

🚇 **[Open Cairo Metro Journey Planner](https://cairo-metro-plannergit-cj72ad9yhetme4hgmq6sj9.streamlit.app/)**

## Objectives

- Find journeys with the fewest number of stops.
- Find the fastest journey, considering travel and transfer times.
- Represent connections between different metro lines.
- Handle directional services and one-way transfers.
- Provide statistics about metro lines.
- Calculate the minimum cost of connecting new stations using a Minimum Spanning Tree (MST).

## Main Features

The Streamlit app has six pages:

1. **Home:** overview of the app and the full Cairo Metro network map, with every line drawn in its own colour.
2. **Journey Planner:** choose a start and a destination, then pick a strategy.
   - **Fewest Stops (BFS):** the route with the minimum number of stops.
   - **Fastest Journey (Dijkstra):** the route with the minimum total travel time, including transfer times and the minutes of each leg.

   Both show the number of stations, stops and line changes, a station-by-station route, the transfer points, and the route highlighted on the network map.
3. **Station Explorer:** search for a station with the project's Hash Table to see its line(s) and whether it is an interchange, and browse all stations in alphabetical order (sorted with the project's Merge Sort).
4. **Network Statistics:** total stations, interchange stations, stations per line (Line 1, Line 2, Line 3 and its two branches), and a table of the interchange stations.
5. **Network Optimization:** builds the Minimum Spanning Tree with Kruskal's algorithm and shows its estimated cost, the selected connections, and the path between two stations that follows only the MST links. You can also **add a new station** at the beginning or end of any line: the station is pushed onto a Stack, the MST is rebuilt, and the app shows the MST cost before and after plus the redrawn map.
6. **About:** the algorithms and data structures used, and the team.

Other features:

- **Directional services and one-way transfers:** connection directions and transfer restrictions are considered when planning journeys.
- **Four lighting themes** (Light, Dark, Ocean, Sunset), switched from the sidebar with the "Change lighting" button.

> **Note on costs:** the cost of a connection is an estimate calculated as travel time × `COST_PER_MIN` (3 in the current data). It is a modelling assumption for the MST demonstration, not a real construction price.

## Data Structures

Stack, Queue, Symbol Table, Binary Search Tree (BST), Balanced Search Tree, Hash Table, Priority Queue, Heap, Union-Find, Undirected Graph, Directed Graph.

Where they appear in the app:

| Data structure | Used for |
|----------------|----------|
| Graph (adjacency list) | Stations and connections |
| Queue | Breadth-first search |
| Priority Queue / Heap | Dijkstra's algorithm |
| Hash Table | Station search |
| Union-Find | Cycle detection in Kruskal's algorithm |
| Stack | History of the stations added on the Network Optimization page |
| BST | Station data and search work |

## Algorithms

Elementary Sorting Algorithms, Merge Sort, Depth-First Search (DFS), Breadth-First Search (BFS), Connected Components, Dijkstra's Shortest Path Algorithm, Minimum Spanning Tree (MST), Kruskal's Algorithm.

Where they appear in the app:

| Algorithm | Used for |
|-----------|----------|
| BFS | Fewest Stops journey |
| Dijkstra | Fastest Journey (travel and transfer times) |
| Merge Sort | Alphabetical station list |
| Kruskal | Minimum Spanning Tree and connection cost |

## Technologies

- Python
- Streamlit (user interface)
- Plotly (network map and charts)
- NetworkX (map layout only)
- pandas
- Git and GitHub for version control and team collaboration

## Getting Started

Install the requirements:

```bash
pip install streamlit plotly networkx pandas
```

Run the web interface:

```bash
streamlit run app.py
```

Run the command-line version:

```bash
python main.py
```

## Project Structure

| File | Purpose |
|------|---------|
| `app.py` | Streamlit user interface |
| `main.py` | Command-line version |
| `metro_data.py` | Stations of each metro line |
| `station.py` | Station representation (name, lines, interchange) |
| `statistics.py` | Station data and metro line statistics |
| `metrograph.py` | The metro network graph |
| `Edge.py` | Connection between two stations |
| `times.py` | Travel times and transfer times |
| `FewestStops.py` | Fewest Stops journey (BFS) |
| `FastestJourney.py` | Fastest Journey (Dijkstra) |
| `Cost_data.py` | Connection costs and Kruskal's MST |
| `Hashtable.py`, `Merge_sort.py`, `Stack.py` | Data structures and algorithms used by the app |

## Team

| Name | GitHub | Module |
|------|--------|--------|
| Nardeen Hany Ghattas | [NardinHany37](https://github.com/NardinHany37) | Data Structures, Sorting & Metro Data |
| Farida Montasser Ebrahim | [FaridaMontasser324](https://github.com/FaridaMontasser324) | Graph Construction & Traversal |
| Noura Emad Hamdy | [alsydnsrnwrtmad-jpg](https://github.com/alsydnsrnwrtmad-jpg) | Priority Queue & Optimization |

## Responsibilities

**Nardeen Hany Ghattas: Data Structures, Sorting & Metro Data**
- Collect and organize metro station and line data.
- Design the station representation.
- Implement Hash Table, Symbol Table, BST.
- Implement Elementary Sorting Algorithms and Merge Sort.
- Prepare metro line statistics.
- Perform data validation and testing.

**Farida Montasser Ebrahim: Graph Construction & Traversal**
- Implement Stack and Queue.
- Design and implement the graph representation using adjacency lists.
- Implement Undirected Graph and Directed Graph.
- Implement DFS, BFS and Connected Components.
- Develop the Fewest Stops algorithm and path reconstruction.
- Handle transfer times and one-way transfers.
- Provide the graph interface and connection information required by Noura's modules.

**Noura Emad Hamdy: Priority Queue & Optimization**
- Implement Heap and Priority Queue.
- Implement Dijkstra's Shortest Path Algorithm.
- Develop the Fastest Journey feature.
- Implement Minimum Spanning Tree (MST), Union-Find and Kruskal's Algorithm.
- Calculate minimum connection costs.

**Shared responsibilities**
- Demo development (Streamlit user interface).
- Integration of all project components.
- Testing and debugging.
- Time and space complexity analysis.
- Benchmarking and doubling ratio.
- Documentation and final presentation.

## Expected Outcome

A working Python application, with a Streamlit interface, that represents the Cairo Metro network and demonstrates the required data structures and algorithms through journey planning, metro statistics, station search and minimum-cost network connection features.
