import streamlit as st
import main as project
from metro_data import blue_line_1, red_line_2, green_line_3, line_3_branches
from metrograph import graph
from FewestStops import fewest_stops
from FastestJourney import fastest_journey
from Cost_data import network_mst
from Edge import Edge
from station import Station
from times import times
from Stack import Stack

# ---------------------------------------------------------
# Cairo Metro Planner - single screen dashboard
# ---------------------------------------------------------
st.set_page_config(
    page_title="Cairo Metro Planner",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROUTES = {
    "Line 1": blue_line_1,
    "Line 2": red_line_2,
    "Line 3": green_line_3,
    "Line 3 - Rod El Farag": line_3_branches["Rod El Farag"],
    "Line 3 - Cairo University": line_3_branches["Cairo University"],
}
LINE_COLORS = {
    "Line 1": "#2563EB",
    "Line 2": "#D97706",
    "Line 3": "#059669",
}
TRANSFER_COLOR = "#7C3AED"

st.markdown("""
<style>
:root { --ink:#17243A; --muted:#718096; --line:#E4EAF2; --paper:#F4F7FB;
        --navy:#172B4D; --blue:#315E9B; --white:#FFFFFF; }
.stApp { background:var(--paper); color:var(--ink); }
header, footer, #MainMenu {visibility:hidden;}
.block-container {padding:1.0rem 1.35rem 0.6rem 1.35rem; max-width:100%;}
h1,h2,h3,p,label { color:var(--ink); }
.metro-head {display:flex;justify-content:space-between;align-items:center;
  background:linear-gradient(110deg,#142B4A,#254D78); color:white;
  border-radius:15px;padding:15px 21px;margin-bottom:12px;}
.metro-head * {color:white!important;margin:0;}
.metro-head .sub {font-size:12px;color:#D8E5F4!important;margin-top:4px;}
.panel {background:white;border:1px solid var(--line);border-radius:13px;
  padding:13px 14px;box-shadow:0 3px 14px rgba(25,45,75,.045);height:100%;}
.panel-title {font-size:15px;font-weight:750;margin:0 0 9px 0;color:#1D3557;}
.small-note {font-size:11px;color:#718096;}
.metric {background:#F5F8FC;border:1px solid #E7EDF5;border-radius:10px;
  padding:8px 10px;text-align:center;}
.metric .v {font-size:20px;font-weight:800;color:#1E4777;}
.metric .k {font-size:10px;color:#718096;}
.station-pill {display:inline-block;padding:5px 8px;border-radius:7px;
  margin:2px;background:#EEF3F9;color:#203B5D;font-size:11px;font-weight:650;}
.stTextInput input,.stNumberInput input,.stSelectbox div[data-baseweb="select"] {
  border-radius:8px!important;border-color:#D8E1EC!important;}
.stButton>button {border-radius:8px;border:1px solid #D5DFEA;background:#F7F9FC;
  color:#24466F;font-weight:650;min-height:34px;}
.stButton>button:hover {border-color:#315E9B;color:#173D6A;background:#EDF4FC;}
div[data-testid="stDataFrame"] {border:1px solid #E7EDF5;border-radius:8px;}
div[data-testid="stExpander"] {border:1px solid #E3EAF2;border-radius:9px;background:white;}
div[data-testid="stAlert"] {padding:7px 11px;}
hr {margin:8px 0;border-color:#E8EDF4;}
[data-testid="stVerticalBlock"] {gap:.45rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="metro-head">
  <div>
    <div style="font-size:23px;font-weight:800;letter-spacing:.2px">CAIRO METRO PLANNER</div>
    <div class="sub">Journey intelligence · Station directory · Network data structures</div>
  </div>
  <div style="text-align:right;font-size:11px;opacity:.9">CAIRO<br>METRO NETWORK</div>
</div>
""", unsafe_allow_html=True)

# One persistent Stack for Undo operations.
if "metro_undo" not in st.session_state:
    st.session_state.metro_undo = Stack()
if "station_page" not in st.session_state:
    st.session_state.station_page = 0
if "from_text" not in st.session_state:
    st.session_state.from_text = "El Marg"
if "to_text" not in st.session_state:
    st.session_state.to_text = "Saad Zaghloul"

def family(line):
    return line.split(" - ")[0]

def rebuild_station_structures():
    """Refresh the project's Station objects, HashTable and BST after edits."""
    project.stations.clear()
    for line_name, route in ROUTES.items():
        for station_name in route:
            if station_name not in project.stations:
                project.stations[station_name] = Station(station_name)
            project.stations[station_name].add_line(line_name)
    for station in project.stations.values():
        station.is_interchange = len(station.lines) > 1
    project.stations_list[:] = list(project.stations.keys())
    project.hash_obj.array = [None] * project.hash_obj.size
    for station in project.stations.values():
        project.hash_obj.add(station)
    project.bst.root = None
    for station_name in project.stations:
        project.bst.insert(station_name)

def all_station_names():
    # Merge Sort is used for the alphabetical directory.
    return project.merge_sort.merge_algo(project.stations_list.copy())

def resolve_station(raw, names):
    raw = raw.strip().casefold()
    if not raw:
        return None
    return next((name for name in names if name.casefold() == raw), None)

def get_station_from_hash(name):
    """Hash-table lookup with quadratic probing, without console printing."""
    if not name:
        return None
    start = project.hash_obj.hash_function(name)
    for i in range(project.hash_obj.size):
        idx = (start + i * i) % project.hash_obj.size
        item = project.hash_obj.array[idx]
        if item is None:
            return None
        if item.name.casefold() == name.casefold():
            return item
    return None

def suggestions(query, names, limit=5):
    q = query.strip().casefold()
    if not q:
        return []
    starts = [n for n in names if n.casefold().startswith(q)]
    contains = [n for n in names if q in n.casefold() and n not in starts]
    return (starts + contains)[:limit]

def add_station(line, at_start, name, minutes):
    route = ROUTES[line]
    neighbour = route[0] if at_start else route[-1]
    if name.casefold() in {n.casefold() for n in project.stations_list}:
        raise ValueError("This station already exists.")
    if (name, neighbour) in times.travel_times.get(line, {}) or (neighbour, name) in times.travel_times.get(line, {}):
        raise ValueError("A connection for this station already exists.")
    if at_start:
        route.insert(0, name)
        edge = Edge(name, neighbour, line, minutes, minutes)
        times.travel_times.setdefault(line, {})[(name, neighbour)] = minutes
    else:
        route.append(name)
        edge = Edge(neighbour, name, line, minutes, minutes)
        times.travel_times.setdefault(line, {})[(neighbour, name)] = minutes
    graph.add_node(name)
    graph.add_edge(edge)
    rebuild_station_structures()
    st.session_state.metro_undo.push({
        "name": name, "line": line, "at_start": at_start,
        "neighbour": neighbour, "minutes": minutes
    })

def undo_last_station():
    if st.session_state.metro_undo.isEmpty():
        return
    item = st.session_state.metro_undo.pop()
    name, line = item["name"], item["line"]
    route = ROUTES[line]
    if item["at_start"] and route[0] == name:
        route.pop(0)
        times.travel_times[line].pop((name, item["neighbour"]), None)
    elif not item["at_start"] and route[-1] == name:
        route.pop()
        times.travel_times[line].pop((item["neighbour"], name), None)
    graph.edges.pop(name, None)
    for node in list(graph.edges):
        graph.edges[node] = [e for e in graph.edges[node] if e.get_destination() != name]
    rebuild_station_structures()

def draw_journey(path):
    if path is None:
        st.warning("No route was found between these stations.")
        return
    if not path:
        st.success("You are already at your destination.")
        return
    dot = [
        "digraph Journey {",
        'rankdir=LR; bgcolor="transparent"; pad="0.15"; nodesep="0.28"; ranksep="0.35";',
        'node [shape=box, style="rounded,filled", fontname="Arial", fontsize=10, margin="0.12,0.08", fontcolor="white", color="white"];',
        'edge [fontname="Arial", fontsize=8, arrowsize=.65, penwidth=2.3];'
    ]
    for i, (src, dst, line, mins) in enumerate(path):
        col = LINE_COLORS.get(family(line), "#315E9B")
        if i == 0:
            dot.append(f'"{src}" [fillcolor="#17365D", shape=oval, label="START\\n{src}"];')
        last = i == len(path) - 1
        changes = not last and family(path[i+1][2]) != family(line)
        if last:
            dot.append(f'"{dst}" [fillcolor="#17365D", shape=oval, label="DESTINATION\\n{dst}"];')
        elif changes:
            dot.append(f'"{dst}" [fillcolor="{TRANSFER_COLOR}", peripheries=2, label="{dst}\\nTRANSFER"];')
        else:
            dot.append(f'"{dst}" [fillcolor="{col}", label="{dst}"];')
        dot.append(f'"{src}" -> "{dst}" [color="{col}", fontcolor="{col}", label="{mins} min"];')
    dot.append("}")
    st.graphviz_chart("\n".join(dot), use_container_width=True)

names = all_station_names()
lookup = {n.casefold(): n for n in names}

# Main layout: directory | journey | station information
left, center, right = st.columns([1.05, 2.25, 1.12], gap="small")

with left:
    st.markdown('<div class="panel"><div class="panel-title">STATION DIRECTORY · A–Z</div>', unsafe_allow_html=True)
    st.caption(f"{len(names)} stations · sorted using Merge Sort")
    # Existing metro map image from the supplied project folder.
    map_path = __import__("pathlib").Path(__file__).with_name("cairo_metro.jfif")
    if map_path.exists():
        st.image(str(map_path), caption="Cairo Metro Network Map", use_container_width=True)
    else:
        st.caption("Metro map image not found beside app.py (cairo_metro.jfif).")
    page_size = 13
    page_count = max(1, (len(names) + page_size - 1) // page_size)
    st.session_state.station_page = min(st.session_state.station_page, page_count - 1)
    p1, p2, p3 = st.columns([1, 2, 1])
    with p1:
        if st.button("‹", key="prev_page", disabled=st.session_state.station_page == 0, use_container_width=True):
            st.session_state.station_page -= 1
            st.rerun()
    with p2:
        st.markdown(f"<div style='text-align:center;padding-top:7px;font-size:11px;color:#60738B'>PAGE {st.session_state.station_page+1} / {page_count}</div>", unsafe_allow_html=True)
    with p3:
        if st.button("›", key="next_page", disabled=st.session_state.station_page >= page_count-1, use_container_width=True):
            st.session_state.station_page += 1
            st.rerun()
    start_idx = st.session_state.station_page * page_size
    for i, station_name in enumerate(names[start_idx:start_idx+page_size], start=start_idx+1):
        st.markdown(
            f'<div style="display:flex;gap:8px;align-items:center;padding:4px 2px;border-bottom:1px solid #F0F3F7">'
            f'<span style="font-size:10px;color:#9AA8B8;width:19px">{i:02}</span>'
            f'<span style="font-size:11px;font-weight:600;color:#294563">{station_name}</span></div>',
            unsafe_allow_html=True
        )
    st.markdown('</div>', unsafe_allow_html=True)

with center:
    st.markdown('<div class="panel"><div class="panel-title">PLAN YOUR JOURNEY</div>', unsafe_allow_html=True)
    fcol, tcol = st.columns(2)
    with fcol:
        from_text = st.text_input("FROM · Type station name", key="from_text", placeholder="Start typing...")
    with tcol:
        to_text = st.text_input("TO · Type station name", key="to_text", placeholder="Start typing...")
    source = resolve_station(from_text, names)
    destination = resolve_station(to_text, names)
    sug1, sug2 = st.columns(2)
    with sug1:
        if from_text.strip() and not source:
            matches = suggestions(from_text, names, 4)
            st.caption("Suggestions: " + (" · ".join(matches) if matches else "No matches"))
    with sug2:
        if to_text.strip() and not destination:
            matches = suggestions(to_text, names, 4)
            st.caption("Suggestions: " + (" · ".join(matches) if matches else "No matches"))
    if source and destination:
        fast_result = fastest_journey(source, destination)
        few_path = fewest_stops(source, destination)
        if fast_result:
            fast_path, total_minutes = fast_result
            changes = sum(1 for a, b in zip(fast_path, fast_path[1:]) if family(a[2]) != family(b[2]))
            m1, m2, m3 = st.columns(3)
            for col, value, label in [
                (m1, f"{len(fast_path)}", "STOPS"),
                (m2, f"{total_minutes} min", "FASTEST TIME"),
                (m3, f"{changes}", "TRANSFERS"),
            ]:
                with col:
                    st.markdown(f'<div class="metric"><div class="v">{value}</div><div class="k">{label}</div></div>', unsafe_allow_html=True)
            st.markdown("<div style='font-size:12px;font-weight:700;color:#294563;margin:9px 0 3px'>JOURNEY GRAPH · SHORTEST-TIME ROUTE (DIJKSTRA)</div>", unsafe_allow_html=True)
            draw_journey(fast_path)
            transfer_points = [b for a, b in zip(fast_path, fast_path[1:]) if family(a[2]) != family(b[2])]
            if transfer_points:
                st.markdown("**Transfer at:** " + " · ".join(transfer_points))
            else:
                st.caption("No line changes required.")
            with st.expander("Compare with fewest-stops route (BFS)"):
                if few_path is None:
                    st.write("No route found.")
                else:
                    st.write(f"{len(few_path)} stops using Breadth-First Search.")
                    st.write(" → ".join([few_path[0][0]] + [edge[1] for edge in few_path]) if few_path else source)
        else:
            st.warning("No valid journey was found.")
    else:
        st.info("Enter two existing station names to display the shortest-time route.")
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="panel"><div class="panel-title">STATION INTELLIGENCE</div>', unsafe_allow_html=True)
    station_query = st.text_input("Find a station", placeholder="Type station name...", key="station_query")
    if station_query.strip():
        exact = resolve_station(station_query, names)
        if exact:
            # HashTable and BST are both used to verify/retrieve the station.
            info = get_station_from_hash(exact)
            tree_hit = project.bst.search(exact)
            if info and tree_hit:
                st.markdown(f"<div style='font-size:16px;font-weight:800;color:#1E4777'>{info.name}</div>", unsafe_allow_html=True)
                st.caption(" · ".join(info.lines))
                if info.is_interchange:
                    st.success("INTERCHANGE STATION")
                    rules = times.transfer_times.get(exact, {})
                    if rules:
                        for (a, b), mins in rules.items():
                            st.markdown(f"<div style='font-size:11px;padding:3px 0;color:#465D78'>{a} ↔ {b} <b style='float:right'>{mins} min</b></div>", unsafe_allow_html=True)
                    else:
                        st.caption("Served by more than one route.")
                else:
                    st.info("Regular station · no transfer")
        else:
            hints = suggestions(station_query, names, 4)
            st.warning("Station not found" + (": " + " · ".join(hints) if hints else ""))
    else:
        st.caption("Station line membership and interchange status appear here.")
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="panel-title">NETWORK OVERVIEW</div>', unsafe_allow_html=True)
    total_interchanges = sum(1 for s in project.stations.values() if s.is_interchange)
    a, b = st.columns(2)
    a.metric("Stations", len(project.stations))
    b.metric("Interchanges", total_interchanges)
    st.caption("Stations per line")
    for line_name, route in ROUTES.items():
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;font-size:10px;padding:2px 0;color:#52657D">'
            f'<span>{line_name}</span><b>{len(route)}</b></div>',
            unsafe_allow_html=True
        )
    mst = network_mst()
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:11px;color:#6B7D92'>KRUSKAL · NETWORK MST</div><div style='font-size:21px;font-weight:800;color:#1E4777'>{mst.total_cost()} <span style='font-size:11px;font-weight:500'>cost units</span></div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Compact controls for the existing add-station / Stack-Undo functionality.
with st.expander("NETWORK MAINTENANCE · Add station / Undo"):
    add_col, undo_col = st.columns([2, 1])
    with add_col:
        chosen_line = st.selectbox("Metro line", list(ROUTES), key="add_line")
        position = st.radio("Connection point", ["At beginning", "At end"], horizontal=True, key="add_position")
        new_station = st.text_input("New station name", key="new_station_name")
        travel_minutes = st.number_input("Travel time to adjacent station (minutes)", min_value=1, max_value=60, value=5, key="new_station_time")
        if st.button("ADD STATION", key="add_station_btn"):
            if not new_station.strip():
                st.error("Enter a station name.")
            else:
                try:
                    add_station(chosen_line, position == "At beginning", new_station.strip(), int(travel_minutes))
                    st.success(f"{new_station.strip()} added. The HashTable, BST, graph and MST data are refreshed.")
                    st.rerun()
                except ValueError as err:
                    st.error(str(err))
    with undo_col:
        st.markdown("**UNDO STACK**")
        st.metric("Pending additions", st.session_state.metro_undo.size())
        if st.button("UNDO LAST ADDITION", disabled=st.session_state.metro_undo.isEmpty(), use_container_width=True):
            undo_last_station()
            st.success("Last station addition was undone.")
            st.rerun()
        if not st.session_state.metro_undo.isEmpty():
            st.caption("Top: " + st.session_state.metro_undo.stack[-1]["name"])

with st.expander("TRANSFER RULES · Existing interchange connections"):
    transfer_rows = [
        {"Station": station, "From line": a, "To line": b, "Minutes": mins}
        for station, rules in times.transfer_times.items()
        for (a, b), mins in rules.items()
    ]
    st.dataframe(transfer_rows, hide_index=True, use_container_width=True, height=220)

st.markdown("<div style='text-align:center;color:#9AA8B8;font-size:10px;padding:7px'>CAIRO METRO PLANNER · Data structures in use: Merge Sort · Hash Table · BST · BFS · Dijkstra · Kruskal · Stack</div>", unsafe_allow_html=True)
