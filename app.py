"""Cairo Metro Journey Planner - Streamlit user interface.

This file is the presentation layer only. It imports the existing project
algorithms and data structures; it does not reimplement BFS, Dijkstra, Hash
Table, Merge Sort, or Kruskal.
"""

from collections import defaultdict
import html
import math

import networkx as nx
import plotly.graph_objects as go
import streamlit as st
import pandas as pd

from metro_data import (
    blue_line_1,
    red_line_2,
    green_line_3,
    line_3_branches,
)

from statistics import get_stations, get_statistics
from Hashtable import Hashtable
from Merge_sort import Merge_sort
from metrograph import graph
from FewestStops import fewest_stops
from FastestJourney import fastest_journey
from Cost_data import kruskal, min_cost_journey, mst_graph, COST_PER_MIN
from times import times


# -----------------------------------------------------------------------------
# App configuration and shared project data
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Cairo Metro Journey Planner",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded",
)

LINE_ROUTES = {
    "Line 1": blue_line_1,
    "Line 2": red_line_2,
    "Line 3": green_line_3,
    "Line 3 - Rod El Farag": line_3_branches["Rod El Farag"],
    "Line 3 - Cairo University": line_3_branches["Cairo University"],
}
LINE_COLORS = {
    "Line 1": "#1677D2",
    "Line 2": "#D93445",
    "Line 3": "#15966A",
    "Line 3 - Rod El Farag": "#15966A",
    "Line 3 - Cairo University": "#15966A",
}

# Create display metadata from the original metro data, without importing
# main.py (which is a command-line program and is not needed by the UI).
STATIONS = get_stations()
stats = get_statistics()
df = stats["df"]

interchange_df = stats["interchange_df"]

STATION_NAMES = list(STATIONS.keys())

HASH_TABLE = Hashtable()
for station_obj in STATIONS.values():
    HASH_TABLE.add(station_obj)

MERGE_SORT = Merge_sort()
SORTED_STATIONS = MERGE_SORT.merge_algo(STATION_NAMES.copy())

INTERCHANGES = [
    name for name, item in STATIONS.items()
    if item.is_interchange
]



# -----------------------------------------------------------------------------
# Styling
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Syne:wght@600;700;800&display=swap');
      .stApp { background: #F5F7FB; color: #17243B; }
      [data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #E6EAF1; }
      h1, h2, h3 { font-family: 'Syne', sans-serif !important; color: #17243B; }
      p, label, div { font-family: 'DM Sans', sans-serif; }
      .hero { padding: 1.4rem 1.6rem; border-radius: 18px;
              background: linear-gradient(115deg,#17243B,#263D60); color: white;
              margin-bottom: 1rem; }
      .hero h1 { color: white !important; margin: 0; font-size: 2.1rem; }
      .hero p { color: #D8E4F4; margin: .45rem 0 0 0; }
      .eyebrow { color: #8FC7FF; font-size: .75rem; font-weight: 700;
                 letter-spacing: .13em; text-transform: uppercase; }
      .metric-card { background: white; border: 1px solid #E6EAF1;
                     border-radius: 15px; padding: 1rem 1.1rem; min-height: 112px; }
      .metric-label { color: #6B7890; font-size: .82rem; font-weight: 600; }
      .metric-value { color: #17243B; font-family: 'Syne',sans-serif;
                      font-size: 1.85rem; font-weight: 800; margin-top: .25rem; }
      .soft-card { background: white; border: 1px solid #E6EAF1;
                   border-radius: 15px; padding: 1rem 1.15rem; }
      .small-muted { color: #6B7890; font-size: .86rem; }
      .route-step { padding: .55rem .75rem; margin: .25rem 0;
                    border-left: 3px solid #CBD5E1; background: white;
                    border-radius: 0 9px 9px 0; }
      .route-step.start { border-left-color: #15966A; }
      .route-step.end { border-left-color: #D93445; }
      .pill { display:inline-block; border-radius:99px; padding:.2rem .55rem;
              background:#EAF1FA; color:#294766; font-size:.75rem; font-weight:700; }
      div.stButton > button[kind="primary"] { background:#1F3A5B; border-color:#1F3A5B; }
    </style>
    """,
    unsafe_allow_html=True,
)


def metric_card(label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="small-muted">{note}</div></div>',
        unsafe_allow_html=True,
    )


def line_family(line):
    return line.split(" - ")[0] if line else "Unknown line"


def count_transfers(path):
    """Count changes between main line families (not Line 3 branches)."""
    transfers = []
    previous_line = None
    for leg in path:
        source, _destination, line = leg[:3]
        if previous_line is not None and line_family(previous_line) != line_family(line):
            transfers.append((source, previous_line, line))
        previous_line = line
    return transfers


def make_network_positions(readable=False):
    """Create stable coordinates from the real graph; spread nodes for journey maps."""
    network = nx.Graph()
    network.add_nodes_from(STATION_NAMES)
    for source in graph.get_nodes():
        for edge in graph.neighbours(source):
            destination = edge.get_destination()
            if source != destination:
                network.add_edge(source, destination)
    if readable:
        # A force-directed layout spreads dense station clusters more clearly.
        return nx.kamada_kawai_layout(network, scale=2.4)
    return nx.spring_layout(network, seed=19, k=0.62, iterations=100)


@st.cache_resource
def get_positions(readable=False):
    return make_network_positions(readable=readable)


def draw_network(highlight_path=None, mst=False, height=620, readable=False):
    """Draw the full metro network; optionally emphasize a journey or MST."""
    positions = get_positions(readable=readable)
    layout_network = nx.Graph()
    layout_network.add_nodes_from(STATION_NAMES)
    for graph_source in graph.get_nodes():
        for graph_edge in graph.neighbours(graph_source):
            graph_destination = graph_edge.get_destination()
            if graph_source != graph_destination:
                layout_network.add_edge(graph_source, graph_destination)
    network_neighbors = layout_network.neighbors
    figure = go.Figure()
    highlight_path = highlight_path or []

    if mst:
        for edge in kruskal.edges():
            x0, y0 = positions[edge.src]
            x1, y1 = positions[edge.dest]
            figure.add_trace(go.Scatter(
                x=[x0, x1], y=[y0, y1], mode="lines",
                line=dict(color="#E3A52D", width=3),
                hoverinfo="text", text=[f"{edge.src} ↔ {edge.dest}<br>Estimated cost: {edge.construction_cost}"] * 2,
                showlegend=False,
            ))
    else:
        # Plot each physical connection once, grouped by its metro line.
        grouped = defaultdict(list)
        seen = set()
        for source in graph.get_nodes():
            for edge in graph.neighbours(source):
                destination = edge.get_destination()
                key = tuple(sorted((source, destination))) + (edge.line,)
                if key in seen:
                    continue
                seen.add(key)
                grouped[edge.line].append((source, destination))
        for line_name, connections in grouped.items():
            xs, ys = [], []
            for source, destination in connections:
                x0, y0 = positions[source]
                x1, y1 = positions[destination]
                xs.extend([x0, x1, None])
                ys.extend([y0, y1, None])
            figure.add_trace(go.Scatter(
                x=xs, y=ys, mode="lines", name=line_name,
                line=dict(color=LINE_COLORS.get(line_name, "#8392A8"), width=3),
                hoverinfo="name", opacity=0.78,
            ))

        # Overlay the selected journey on top of the full network.
        if highlight_path:
            hx, hy = [], []
            for source, destination, *_rest in highlight_path:
                x0, y0 = positions[source]
                x1, y1 = positions[destination]
                hx.extend([x0, x1, None])
                hy.extend([y0, y1, None])
            figure.add_trace(go.Scatter(
                x=hx, y=hy, mode="lines", name="Selected journey",
                line=dict(color="#F0A52B", width=7), hoverinfo="skip",
            ))

    # All station dots and labels.
    node_x, node_y, node_text, node_colors, node_sizes = [], [], [], [], []
    route_stations = set()
    transfer_stations = {item[0] for item in count_transfers(highlight_path)}
    for item in highlight_path:
        route_stations.update([item[0], item[1]])
    for name in STATION_NAMES:
        x, y = positions[name]
        node_x.append(x); node_y.append(y); node_text.append(name)
        if name in transfer_stations:
            node_colors.append("#8B5CF6")
        else:
            node_colors.append("#F0A52B" if name in route_stations else ("#17243B" if STATIONS[name].is_interchange else "#FFFFFF"))
        node_sizes.append(15 if name in transfer_stations else (12 if name in route_stations else (10 if STATIONS[name].is_interchange else 7)))
    label_positions = ["top center"] * len(STATION_NAMES)
    if readable:
        # Put each station label in the least-used direction around that node.
        directions = [
            "top center", "top right", "middle right", "bottom right",
            "bottom center", "bottom left", "middle left", "top left",
        ]
        for index, name in enumerate(STATION_NAMES):
            neighbor_directions = []
            for neighbor in network_neighbors(name):
                dx = positions[neighbor][0] - positions[name][0]
                dy = positions[neighbor][1] - positions[name][1]
                if dx or dy:
                    angle = (math.atan2(dy, dx) + 2 * math.pi) % (2 * math.pi)
                    neighbor_directions.append(int(round(angle / (math.pi / 4))) % 8)
            counts = [neighbor_directions.count(direction) for direction in range(8)]
            label_positions[index] = directions[counts.index(min(counts))]

    figure.add_trace(go.Scatter(
        x=node_x, y=node_y, mode="markers+text", text=node_text,
        textposition=label_positions, textfont=dict(size=7 if readable else 8, color="#334155"),
        marker=dict(size=node_sizes, color=node_colors, line=dict(color="#42536B", width=1.2)),
        hovertemplate="%{text}<extra></extra>", name="Stations",
    ))

    if highlight_path:
        first, last = highlight_path[0][0], highlight_path[-1][1]
        for name, color, label in [(first, "#15966A", "Start"), (last, "#D93445", "Destination")]:
            x, y = positions[name]
            figure.add_trace(go.Scatter(
                x=[x], y=[y], mode="markers+text", text=[label],
                textposition="bottom center", marker=dict(size=17, color=color, line=dict(color="white", width=2)),
                showlegend=False, hovertemplate=f"{label}: {name}<extra></extra>",
            ))

    figure.update_layout(
        height=height, margin=dict(l=8, r=8, t=12, b=8),
        paper_bgcolor="white", plot_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
        hovermode="closest",
    )
    return figure


def show_route_result(path, total_time=None, mode="fewest"):
    if path is None:
        st.error("No journey was found. Please check the selected stations.")
        return
    if not path:
        st.success("You are already at your destination. No stops are needed.")
        return

    transfers = count_transfers(path)
    start, destination = path[0][0], path[-1][1]
    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        metric_card("STATIONS IN ROUTE", len(path) + 1)
    with col_b:
        metric_card("STOPS", len(path))
    with col_c:
        metric_card("LINE CHANGES", len(transfers))
    with col_d:
        metric_card("TRAVEL TIME", f"{total_time} min" if total_time is not None else "—", "Including transfers" if mode == "fastest" else "Not calculated for BFS")

    map_col, detail_col = st.columns([1.65, 1])
    with map_col:
        st.markdown("#### Metro network · selected route highlighted")
        st.plotly_chart(
            draw_network(path, readable=True),
            use_container_width=True,
            config={"displayModeBar": False},
        )
    with detail_col:
        st.markdown("#### Your journey")
        st.markdown("**Station-by-station route**")
        station_sequence = [start] + [leg[1] for leg in path]
        for station_index, station_name in enumerate(station_sequence):
            is_start = station_index == 0
            is_destination = station_index == len(station_sequence) - 1
            marker = "🟢" if is_start else ("🔴" if is_destination else "●")
            station_label = "Starting station" if is_start else ("Destination" if is_destination else "Station")
            detail_html = ""

            if not is_destination:
                leg = path[station_index]
                next_station = leg[1]
                line = leg[2]
                if mode == "fastest":
                    detail_html = (
                        f'<div class="small-muted">Next: {html.escape(next_station)} · '
                        f'{html.escape(line)} · {leg[3]} min travel</div>'
                    )
                else:
                    detail_html = (
                        f'<div class="small-muted">Next: {html.escape(next_station)} · '
                        f'{html.escape(line)}</div>'
                    )

            transfer_html = ""
            if 0 < station_index < len(path):
                previous_line = path[station_index - 1][2]
                next_line = path[station_index][2]
                if line_family(previous_line) != line_family(next_line):
                    transfer_minutes = times.transfer_times.get(station_name, {}).get(
                        (previous_line, next_line)
                    ) if mode == "fastest" else None
                    transfer_text = f"Change line: {previous_line} → {next_line}"
                    if transfer_minutes is not None:
                        transfer_text += f" · {transfer_minutes} min transfer"
                    transfer_html = f'<div class="small-muted"><b>↔ Transfer here:</b> {html.escape(transfer_text)}</div>'

            st.markdown(
                f'<div class="route-step"><b>{marker} {html.escape(station_name)}</b>'
                f'<div class="small-muted">{station_label}</div>{detail_html}{transfer_html}</div>',
                unsafe_allow_html=True,
            )

        if transfers:
            st.markdown("**Transfer points**")
            for station_name, old_line, new_line in transfers:
                transfer_minutes = times.transfer_times.get(station_name, {}).get(
                    (old_line, new_line)
                ) if mode == "fastest" else None
                transfer_detail = f" · {transfer_minutes} min transfer" if transfer_minutes is not None else ""
                st.write(f"• **{station_name}** — {old_line} → {new_line}{transfer_detail}")
        else:
            st.caption("No line changes required.")


# -----------------------------------------------------------------------------
# Sidebar navigation
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🚇 Cairo Metro")
    st.caption("Journey Planner · DSA Project")
    page = st.radio(
        "NAVIGATION",
        ["Home", "Journey Planner", "Station Explorer", "Network Statistics", "Network Optimization", "About"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("<span class='small-muted'>Light theme · Cairo Metro network</span>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Home / Dashboard
# -----------------------------------------------------------------------------
if page == "Home":
    st.markdown(
        '<div class="hero"><div class="eyebrow">SMART PUBLIC TRANSPORT</div>'
        '<h1>Cairo Metro Journey Planner</h1>'
        '<p>Explore the network, find the route that fits your needs, and understand how the metro connects.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown("### What would you like to do?")
    cards = st.columns(3)
    with cards[0]:
        st.markdown('<div class="soft-card"><h3>🧭 Plan a journey</h3><p class="small-muted">Compare the fewest-stops route with the fastest journey.</p></div>', unsafe_allow_html=True)
    with cards[1]:
        st.markdown('<div class="soft-card"><h3>🔎 Explore stations</h3><p class="small-muted">Search stations using the project Hash Table and browse the A–Z list.</p></div>', unsafe_allow_html=True)
    with cards[2]:
        st.markdown('<div class="soft-card"><h3>🔗 Optimize the network</h3><p class="small-muted">See the minimum spanning tree selected by Kruskal’s algorithm.</p></div>', unsafe_allow_html=True)
    st.markdown("### Cairo Metro network")
    st.plotly_chart(draw_network(readable=True), use_container_width=True, config={"displayModeBar": False})


# -----------------------------------------------------------------------------
# Journey Planner
# -----------------------------------------------------------------------------
elif page == "Journey Planner":
    st.title("Journey Planner")
    st.caption("Choose your start and destination, then select the route strategy.")
    left, right = st.columns(2)
    with left:
        start = st.selectbox("Starting station", SORTED_STATIONS, index=0, key="journey_start")
    with right:
        destination = st.selectbox("Destination station", SORTED_STATIONS, index=min(1, len(SORTED_STATIONS)-1), key="journey_end")
    method = st.radio("Route strategy", ["Fewest Stops (BFS)", "Fastest Journey (Dijkstra)"], horizontal=True)
    if st.button("Find my journey", type="primary", use_container_width=True):
        if start == destination:
            st.info("Start and destination are the same station.")
        elif method.startswith("Fewest"):
            path = fewest_stops(start, destination)
            show_route_result(path, mode="fewest")
        else:
            result = fastest_journey(start, destination)
            if result is None:
                show_route_result(None, mode="fastest")
            else:
                path, total = result
                show_route_result(path, total_time=total, mode="fastest")


# -----------------------------------------------------------------------------
# Station Explorer: Hash Table search + Merge Sort A-Z
# -----------------------------------------------------------------------------
elif page == "Station Explorer":
    st.title("Station Explorer")
    st.caption("Find station details or browse the full station list in alphabetical order.")
    query = st.text_input("Search for a station", placeholder="e.g. Sadat, Maadi, Attaba")
    if st.button("Search station", type="primary"):
        if not query.strip():
            st.warning("Please enter a station name.")
        else:
            found = HASH_TABLE.search(query.strip())
            if found is None:
                st.error("Station not found. Check the spelling and try again.")
            else:
                a, b = st.columns(2)
                with a: metric_card("STATION", found.name)
                with b: metric_card("TYPE", "Interchange" if found.is_interchange else "Regular station")
                st.markdown("**Connected line(s)**")
                for line in found.lines:
                    st.markdown(f'<span class="pill">{line}</span> ', unsafe_allow_html=True)

    st.divider()
    st.markdown("### All stations <span class='pill'>A–Z Sorted</span>", unsafe_allow_html=True)
    st.caption(f"{len(SORTED_STATIONS)} stations · Sorted using the project's Merge Sort")
    # Fill each column from top to bottom so the A–Z order reads vertically.
    station_columns = st.columns(3)
    rows_per_column = math.ceil(len(SORTED_STATIONS) / 3)
    for column_index, column in enumerate(station_columns):
        column_stations = SORTED_STATIONS[
            column_index * rows_per_column:(column_index + 1) * rows_per_column
        ]
        with column:
            for name in column_stations:
                suffix = " · Interchange" if STATIONS[name].is_interchange else ""
                st.markdown(
                    f'<div class="soft-card" style="padding:.65rem .9rem;margin:.35rem 0;">'
                    f'<b>{html.escape(name)}</b><br>'
                    f'<span class="small-muted">{html.escape(", ".join(STATIONS[name].lines) + suffix)}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )


# -----------------------------------------------------------------------------
# Network Statistics
# -----------------------------------------------------------------------------

elif page == "Network Statistics":

    st.title("Network Statistics")
    st.caption("Overview of Cairo Metro stations across all lines.")

    line_data = [
        ("Line 1", stats["line_1"], "#1677D2"),
        ("Line 2", stats["line_2"], "#D93445"),
        ("Line 3", stats["line_3"], "#15966A"),
        ("Rod El Farag", stats["rod_el_farag"], "#35B889"),
        ("Cairo University", stats["cairo_university"], "#75C9A8"),
    ]

    st.subheader("Stations per Line")

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card("TOTAL STATIONS", stats["total_stations"])

    with col2:
        metric_card("INTERCHANGE STATIONS", stats["total_interchanges"])

    with col3:
        metric_card("METRO LINES", 3)

    fig = go.Figure()

    for name, count, color in line_data:
        fig.add_trace(go.Bar(
            x=[name],
            y=[count],
            name=name,
            marker_color=color,
            text=[count],
            textposition="outside",
            textfont=dict(
                family="DM Sans",
                size=16,
                color=color
            ),
            showlegend=False
        ))

    fig.update_layout(
        height=430,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="DM Sans",
            size=14,
            color="#334155"
        ),
        xaxis=dict(
            title=None,
            showticklabels=True,
            tickfont=dict(
                family="DM Sans",
                size=13,
                color="#334155"
            ),
            showgrid=False
        ),
        yaxis=dict(
            title="Number of Stations",
            title_font=dict(
                family="DM Sans",
                size=14,
                color="#475569"
            ),
            tickfont=dict(
                family="DM Sans",
                size=12,
                color="#64748B"
            ),
            gridcolor="#E9EEF5",
            rangemode="tozero"
        ),
        margin=dict(l=30, r=30, t=40, b=50),
        bargap=0.45,
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.subheader("Interchange Stations")

    st.dataframe(
        interchange_df,
        use_container_width=True,
        hide_index=True
    )


# -----------------------------------------------------------------------------
# Network Optimization: Kruskal / MST
# -----------------------------------------------------------------------------
elif page == "Network Optimization":
    st.title("Network Optimization")
    st.caption("How can all stations stay connected using a minimum-cost set of links?")
    st.markdown(
        '<div class="soft-card"><h3>What does the Minimum Spanning Tree do?</h3>'
        '<p> Kruskal’s algorithm selects a set of existing connections that connects the whole network '
        'without creating cycles, while minimizing the sum of the edge weights.</p>'
        '<p class="small-muted">This is a network-design demonstration, not a passenger route.</p></div>',
        unsafe_allow_html=True,
    )
    total_cost = kruskal.total_cost()
    edge_count = len(kruskal.edges())
    a, b, c = st.columns(3)
    with a: metric_card("ESTIMATED CONNECTION COST", total_cost, "Assumption: travel time × 3")
    with b: metric_card("SELECTED CONNECTIONS", edge_count, "MST edges")
    with c: metric_card("STATIONS CONNECTED", len(STATIONS), "Target: full network")
    st.markdown("### Minimum spanning tree")
    st.plotly_chart(draw_network(mst=True, readable=True), use_container_width=True, config={"displayModeBar": False})
    st.info(f"The project currently estimates each connection weight as travel time × {COST_PER_MIN}. It is not a real construction-price estimate.")

    st.markdown("### Path inside the optimized network")
    p1, p2 = st.columns(2)
    with p1: source = st.selectbox("Source station", SORTED_STATIONS, key="mst_source")
    with p2: target = st.selectbox("Destination station", SORTED_STATIONS, index=min(1, len(SORTED_STATIONS)-1), key="mst_target")
    if st.button("Find MST connection path", type="primary"):
        result = min_cost_journey(source, target)
        if result is None:
            st.error("No connection path was found in the MST.")
        elif not result[0]:
            st.success("Both selections are the same station.")
        else:
            path, path_cost = result
            metric_card("ESTIMATED PATH COST", path_cost)
            st.write(" → ".join([path[0][0]] + [item[1] for item in path]))
            st.caption("This path follows the MST links; it is not necessarily the fastest passenger journey.")


# -----------------------------------------------------------------------------
# About
# -----------------------------------------------------------------------------
elif page == "About":
    st.title("About the Project")
    st.markdown(
        '<div class="hero"><div class="eyebrow">ELE331 · DATA STRUCTURES & ALGORITHMS</div>'
        '<h1>Cairo Metro Journey Planner</h1>'
        '<p>A Python application that demonstrates how data structures and graph algorithms can support metro journey planning and network analysis.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown("### Main algorithms and data structures")
    tech = [
        ("BFS", "Finds a route with the fewest stops."),
        ("Dijkstra + Priority Queue / Heap", "Finds the fastest journey using travel and transfer times."),
        ("Graph + Adjacency List", "Represents stations and connections."),
        ("Hash Table", "Searches for station information."),
        ("Merge Sort", "Sorts station names alphabetically."),
        ("Kruskal + Union-Find", "Builds a minimum spanning tree for network optimization."),
        ("BST", "Included in the project's station data/search work."),
        ("Stack and Queue", "Core linear data structures used in the project algorithms."),
    ]
    for name, description in tech:
        st.markdown(f"**{name}**  ")
        st.caption(description)
    st.markdown("### Team")
    st.write("- Nardine Hany Ghetas")
    st.write("- Farida Montasser Ebrahim")
    st.write("- Noura Emad Hamdy")
    st.caption("Built with Python and Streamlit for the ELE331 project.")
