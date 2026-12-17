"""Cairo Metro Journey Planner - Streamlit user interface.

This file is the presentation layer only. It imports the existing project
algorithms and data structures; it does not reimplement BFS, Dijkstra, Hash
Table, Merge Sort, or Kruskal.
"""

from collections import defaultdict
import base64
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
# --- Added for the Optimize page: supplies min_cost_journey / mst_graph when Cost_data.py lacks them ---
from collections import deque as _deque
import Cost_data as _cost_module
from Edge import Edge as _Edge

if not hasattr(_cost_module, "_ui_owns_mst_graph"):
    _cost_module._ui_owns_mst_graph = not hasattr(_cost_module, "mst_graph")


def _build_mst_graph():
    """MST as an adjacency list: station -> [(neighbour, cost, line), ...]."""
    adjacency = {}
    for e in _cost_module.kruskal.edges():
        line = getattr(e, "line", None)
        adjacency.setdefault(e.src, []).append((e.dest, e.construction_cost, line))
        adjacency.setdefault(e.dest, []).append((e.src, e.construction_cost, line))
    return adjacency


def _refresh_cost_data():
    """Rebuild the Kruskal MST (and mst_graph) after stations were added."""
    _cost_module.kruskal = _cost_module.network_mst()
    if _cost_module._ui_owns_mst_graph:
        _cost_module.mst_graph = _build_mst_graph()
    _cost_module._ui_node_count = len(graph.get_nodes())


def _min_cost_journey(source, target):
    """Path that follows only the MST links: None, ([], 0) or (path, total_cost)."""
    adjacency = _cost_module.mst_graph
    if source not in adjacency or target not in adjacency:
        return None
    if source == target:
        return [], 0
    came_from = {source: None}
    queue = _deque([source])
    while queue:
        current = queue.popleft()
        if current == target:
            break
        for neighbour, cost, line in adjacency[current]:
            if neighbour not in came_from:
                came_from[neighbour] = (current, cost, line)
                queue.append(neighbour)
    if target not in came_from:
        return None
    path, node = [], target
    while came_from[node] is not None:
        previous, cost, line = came_from[node]
        path.append((previous, node, line, cost))
        node = previous
    path.reverse()
    return path, sum(leg[3] for leg in path)


if not hasattr(_cost_module, "min_cost_journey"):
    _cost_module.min_cost_journey = _min_cost_journey
if getattr(_cost_module, "_ui_node_count", None) != len(graph.get_nodes()):
    _refresh_cost_data()

from Cost_data import kruskal, min_cost_journey, mst_graph, COST_PER_MIN
from times import times


# -----------------------------------------------------------------------------
# App configuration and shared project data
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Cairo Metro Journey Planner",
    page_icon="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnIiB4MT0iMCIgeTE9IjAiIHgyPSIxIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjMEUyNzQ3Ii8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjMUQ1RkQxIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0IiByeD0iMTUiIGZpbGw9InVybCgjZykiLz48ZyB0cmFuc2Zvcm09InRyYW5zbGF0ZSgxNCAxMykgc2NhbGUoMS41KSIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuOSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cmVjdCB4PSI1IiB5PSIzIiB3aWR0aD0iMTQiIGhlaWdodD0iMTQiIHJ4PSI0Ii8+PHBhdGggZD0iTTUgMTFoMTQiLz48cGF0aCBkPSJNOSAyMWwyLTRNMTUgMjFsLTItNCIvPjxjaXJjbGUgY3g9IjkiIGN5PSIxNCIgcj0iLjciIGZpbGw9IiNmZmYiLz48Y2lyY2xlIGN4PSIxNSIgY3k9IjE0IiByPSIuNyIgZmlsbD0iI2ZmZiIvPjwvZz48L3N2Zz4=",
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
# Themes
#
# Every colour on the page comes from ONE place: the theme dictionary below.
# theme_css() turns the active theme into CSS variables, and all the rules in
# BASE_CSS only use those variables. So the text, cards, buttons, inputs,
# dropdowns, tables, alerts and Plotly charts always follow the same palette.
# (The metro LINE colours on the graph are not themed - only the page colours.)
# -----------------------------------------------------------------------------
HERO_OVERLAY = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI2NDAiIGhlaWdodD0iMjQwIiB2aWV3Qm94PSIwIDAgNjQwIDI0MCIgZmlsbD0ibm9uZSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNNDAgMTkwIEgyMzAgTDMwMCAxMjAgSDQ3MCBMNTQwIDUwIEg2MjAiIHN0cm9rZT0iIzREQTNGRiIgc3Ryb2tlLXdpZHRoPSI2IiBvcGFjaXR5PSIuNTUiLz48cGF0aCBkPSJNMTEwIDIwIFYxMDAgTDE3MCAxNjAgSDQwMCBMNDYwIDIyMCIgc3Ryb2tlPSIjRkY2QjdEIiBzdHJva2Utd2lkdGg9IjYiIG9wYWNpdHk9Ii40NSIvPjxwYXRoIGQ9Ik0yMCAxMTAgSDIxMCBMMjcwIDUwIEg0MjAgTDQ4MCAxMTAgSDYwMCIgc3Ryb2tlPSIjMkRENEEwIiBzdHJva2Utd2lkdGg9IjYiIG9wYWNpdHk9Ii41Ii8+PGcgZmlsbD0iIzBGMkI0RCIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjMiIG9wYWNpdHk9Ii45Ij48Y2lyY2xlIGN4PSIyMzAiIGN5PSIxOTAiIHI9IjciLz48Y2lyY2xlIGN4PSIzMDAiIGN5PSIxMjAiIHI9IjciLz48Y2lyY2xlIGN4PSI0NzAiIGN5PSIxMjAiIHI9IjciLz48Y2lyY2xlIGN4PSI1NDAiIGN5PSI1MCIgcj0iNyIvPjxjaXJjbGUgY3g9IjE3MCIgY3k9IjE2MCIgcj0iNyIvPjxjaXJjbGUgY3g9IjQwMCIgY3k9IjE2MCIgcj0iNyIvPjxjaXJjbGUgY3g9IjI3MCIgY3k9IjUwIiByPSI3Ii8+PGNpcmNsZSBjeD0iNDIwIiBjeT0iNTAiIHI9IjciLz48Y2lyY2xlIGN4PSIyMTAiIGN5PSIxMTAiIHI9IjciLz48Y2lyY2xlIGN4PSI0ODAiIGN5PSIxMTAiIHI9IjciLz48L2c+PC9zdmc+"

THEMES = [
    {
        "name": "Light", "swatch": "#4776E6", "scheme": "light",
        "ink": "#17243B", "muted": "#5B6B82", "line": "#E2E8F0", "card": "#FFFFFF",
        "bg": "radial-gradient(1000px 450px at 90% 0%, #DFEAFE 0%, transparent 65%), #F4F7FC",
        "sidebar": "linear-gradient(180deg,#FFFFFF,#F0F5FF)", "sidebar_border": "#E2E8F0",
        "hero": "linear-gradient(115deg,#102747,#2459A6,#4776E6)",
        "accent": "linear-gradient(180deg,#4776E6,#38BDF8)", "accent_solid": "#2F66D0",
        "btn": "linear-gradient(135deg,#2459A6,#3B68D6)", "btn_shadow": "rgba(71,118,230,.25)",
        "badge": "linear-gradient(135deg,#102747,#4776E6)",
        "badge2": "linear-gradient(135deg,#E5EDFF,#DDF7F5)",
        "pill_bg": "#E8F0FF", "pill_text": "#2459A6",
        "input_bg": "#FFFFFF", "input_border": "#D6DFEC",
        "nav_hover": "#EDF3FF",
        "nav_active": "linear-gradient(90deg,#E3ECFF,#F0F5FF)",
        "nav_active_border": "#C5D6FA", "nav_active_text": "#2459A6",
    },
    {
        "name": "Dark", "swatch": "#38BDF8", "scheme": "dark",
        "ink": "#E8EEF8", "muted": "#A9B8CC", "line": "#2A3A55", "card": "#141F33",
        "bg": "radial-gradient(1000px 450px at 90% 0%, #172D50 0%, transparent 65%), #0B1220",
        "sidebar": "linear-gradient(180deg,#111D31,#0B1220)", "sidebar_border": "#26354E",
        "hero": "linear-gradient(115deg,#080F1D,#12345A,#075985)",
        "accent": "linear-gradient(180deg,#38BDF8,#2DD4BF)", "accent_solid": "#38BDF8",
        "btn": "linear-gradient(135deg,#0369A1,#2563EB)", "btn_shadow": "rgba(56,189,248,.22)",
        "badge": "linear-gradient(135deg,#12345A,#075985)",
        "badge2": "linear-gradient(135deg,#1D3555,#164E63)",
        "pill_bg": "#1B3554", "pill_text": "#BAE6FD",
        "input_bg": "#111D31", "input_border": "#344761",
        "nav_hover": "#1B2B43",
        "nav_active": "linear-gradient(90deg,#1C3B60,#172D4A)",
        "nav_active_border": "#315A80", "nav_active_text": "#BAE6FD",
    },
    {
        "name": "Ocean", "swatch": "#0D9488", "scheme": "light",
        "ink": "#123B42", "muted": "#4A6F73", "line": "#CDE5E4", "card": "#FFFFFF",
        "bg": "radial-gradient(1000px 450px at 90% 0%, #CDEFEA 0%, transparent 65%), #EFF9F8",
        "sidebar": "linear-gradient(180deg,#FFFFFF,#E8F7F5)", "sidebar_border": "#CDE5E4",
        "hero": "linear-gradient(115deg,#073B40,#087E79,#14B8A6)",
        "accent": "linear-gradient(180deg,#0D9488,#38BDF8)", "accent_solid": "#0D9488",
        "btn": "linear-gradient(135deg,#066B66,#0B857C)", "btn_shadow": "rgba(13,148,136,.23)",
        "badge": "linear-gradient(135deg,#075E59,#0D9488)",
        "badge2": "linear-gradient(135deg,#D7F5EF,#DDF4FF)",
        "pill_bg": "#DDF5EF", "pill_text": "#087E79",
        "input_bg": "#FFFFFF", "input_border": "#BBDDD8",
        "nav_hover": "#E1F5F1",
        "nav_active": "linear-gradient(90deg,#D5F1EA,#E8F8F5)",
        "nav_active_border": "#A9DCD1", "nav_active_text": "#087E79",
    },
    {
        "name": "Sunset", "swatch": "#EA580C", "scheme": "light",
        "ink": "#43252D", "muted": "#7F5E5C", "line": "#F0D9CC", "card": "#FFFEFC",
        "bg": "radial-gradient(1000px 450px at 90% 0%, #FFE1CA 0%, transparent 65%), #FFF7F1",
        "sidebar": "linear-gradient(180deg,#FFFEFC,#FFF0E3)", "sidebar_border": "#F0D9CC",
        "hero": "linear-gradient(115deg,#35152F,#8B3156,#E76A36)",
        "accent": "linear-gradient(180deg,#F97316,#EC4899)", "accent_solid": "#D9500F",
        "btn": "linear-gradient(135deg,#B93A0B,#D9482F)", "btn_shadow": "rgba(234,88,12,.22)",
        "badge": "linear-gradient(135deg,#7C2D4E,#EA580C)",
        "badge2": "linear-gradient(135deg,#FFE7D6,#FFE1E9)",
        "pill_bg": "#FFE8D9", "pill_text": "#A33D18",
        "input_bg": "#FFFEFC", "input_border": "#EBCDBB",
        "nav_hover": "#FFEBDD",
        "nav_active": "linear-gradient(90deg,#FFE0C8,#FFF0E3)",
        "nav_active_border": "#F2C2A3", "nav_active_text": "#A33D18",
    },
]


def current_theme():
    """The theme chosen with the 'Change lighting' button (Light by default)."""
    return THEMES[st.session_state.get("ui_theme", 0) % len(THEMES)]


FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700"
    "&family=Syne:wght@600;700;800&display=swap');"
)

BASE_CSS = """
/* ---------- Page ---------- */
.stApp { background: var(--bg) !important; color: var(--ink) !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"], .main { background: transparent !important; }
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stHeader"] button, [data-testid="stHeader"] svg, [data-testid="stHeader"] span,
[data-testid="stToolbar"] button, [data-testid="stToolbar"] svg { color: var(--ink) !important; }
.block-container { padding-top: 2.2rem; max-width: 1280px; }
h1, h2, h3, h4, h5 { font-family: 'Syne', sans-serif !important; color: var(--ink) !important; letter-spacing: -.01em; }
h1 { font-weight: 800 !important; }
p, label, div { font-family: 'DM Sans', sans-serif; }
.stApp a { color: var(--accent-solid); }
hr { border-color: var(--line) !important; }

/* ---------- Text colours (inside Streamlit markdown / labels / captions) ---------- */
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stMarkdownContainer"] strong,
.stApp [data-testid="stWidgetLabel"] p,
.stApp label { color: var(--ink) !important; }
.stApp .small-muted,
.stApp [data-testid="stMarkdownContainer"] p.small-muted,
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] [data-testid="stMarkdownContainer"] p { color: var(--muted) !important; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: var(--sidebar) !important; border-right: 1px solid var(--sidebar-border) !important;
                            box-shadow: 4px 0 24px rgba(15,30,54,.04); }
[data-testid="stSidebarContent"] { background: transparent !important; }
[data-testid="stSidebar"] * { color: var(--ink); }
.brand { display:flex; align-items:center; gap:.75rem; margin:.15rem 0 .2rem 0; }
.brand .badge { width:42px; height:42px; border-radius:13px; display:flex; align-items:center; justify-content:center;
                background: var(--badge); box-shadow:0 8px 18px rgba(29,95,209,.30); }
.brand-name { font-family:'Syne',sans-serif; font-weight:800; font-size:1.3rem; color: var(--ink); line-height:1.1; }
[data-testid="stSidebar"] div[role="radiogroup"] > label { padding:.55rem .8rem; border-radius:12px; margin:.14rem 0;
                border:1px solid transparent; transition:all .15s ease; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:hover { background: var(--nav-hover) !important; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
                background: var(--nav-active) !important; border: 1px solid var(--nav-active-border) !important; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
                color: var(--nav-active-text) !important; font-weight: 700; }

/* ---------- Hero (always light text: every hero gradient is dark) ---------- */
.hero { position:relative; overflow:hidden; padding:1.7rem 1.9rem; border-radius:22px; margin-bottom:1.1rem; color:#FFFFFF;
        background: var(--hero-img) no-repeat right -20px center / auto 125%, var(--hero) !important;
        box-shadow: 0 18px 40px rgba(14,39,71,.22); }
.stApp .hero h1 { color:#FFFFFF !important; margin:0; font-size:2.2rem; }
.stApp [data-testid="stMarkdownContainer"] .hero p { color:#E3EEFA !important; margin:.5rem 0 0 0; max-width:560px; }
.stApp .hero .eyebrow { color:#A9DBFF !important; font-size:.75rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; }

/* ---------- Cards ---------- */
.metric-card { position:relative; overflow:hidden; background: var(--card) !important; border:1px solid var(--line);
               border-radius:16px; padding:1rem 1.15rem 1rem 1.3rem; min-height:112px;
               box-shadow:0 6px 18px rgba(15,30,54,.05); }
.metric-card::before { content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background: var(--accent); }
.metric-label { color: var(--muted) !important; font-size:.76rem; font-weight:700; letter-spacing:.06em; }
.metric-value { color: var(--ink) !important; font-family:'Syne',sans-serif; font-size:1.9rem; font-weight:800; margin-top:.25rem; }
.soft-card { background: var(--card) !important; border:1px solid var(--line); color: var(--ink); border-radius:16px;
             padding:1.1rem 1.2rem; box-shadow:0 6px 18px rgba(15,30,54,.05);
             transition: transform .15s ease, box-shadow .15s ease; }
.soft-card:hover { transform: translateY(-3px); box-shadow: 0 14px 30px rgba(15,30,54,.10); }
.soft-card h3 { margin:.55rem 0 .25rem 0; font-size:1.15rem; }
.icon-badge { width:44px; height:44px; border-radius:13px; display:flex; align-items:center; justify-content:center;
              background: var(--badge2); }
.small-muted { color: var(--muted); font-size:.86rem; }
.route-step { padding:.6rem .85rem; margin:.3rem 0; border-left:4px solid var(--line); background: var(--card) !important;
              color: var(--ink); border-radius:0 12px 12px 0; box-shadow:0 3px 10px rgba(15,30,54,.04); }
.route-step.start { border-left-color:#15966A; }
.route-step.end { border-left-color:#D93445; }
.dot { display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:.4rem; vertical-align:middle;
       box-shadow:0 0 0 3px rgba(100,116,139,.18); background:#64748B; }
.dot.start { background:#15966A; box-shadow:0 0 0 3px rgba(21,150,106,.22); }
.dot.end { background:#D93445; box-shadow:0 0 0 3px rgba(217,52,69,.22); }
.dot.mid { background: var(--accent-solid); box-shadow:0 0 0 3px rgba(100,140,220,.22); }
.stApp .pill { display:inline-block; border-radius:99px; padding:.2rem .65rem; font-size:.75rem; font-weight:700;
               background: var(--pill-bg) !important; color: var(--pill-text) !important; }

/* ---------- Buttons ---------- */
div.stButton > button { border-radius:12px; }
div.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {
        background: var(--btn) !important; border:none !important; border-radius:12px; font-weight:700;
        box-shadow: 0 8px 18px var(--btn-shadow); }
div.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.08); }
/* Button labels are <p> tags inside a markdown container, so they need their own colour rule. */
.stApp button[data-testid="stBaseButton-primary"],
.stApp button[data-testid="stBaseButton-primary"] [data-testid="stMarkdownContainer"] p,
.stApp button[kind="primary"],
.stApp button[kind="primary"] [data-testid="stMarkdownContainer"] p { color:#FFFFFF !important; }
button[data-testid="stBaseButton-secondary"], div.stButton > button[kind="secondary"] {
        background: var(--card) !important; border:1px solid var(--line) !important; }
.stApp button[data-testid="stBaseButton-secondary"] [data-testid="stMarkdownContainer"] p,
.stApp button[kind="secondary"] [data-testid="stMarkdownContainer"] p { color: var(--ink) !important; }

/* ---------- Inputs, dropdowns, number steppers ---------- */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, div[data-baseweb="base-input"] {
        background: var(--input-bg) !important; border-color: var(--input-border) !important; border-radius:11px !important; }
div[data-baseweb="input"]:focus-within > div, div[data-baseweb="select"]:focus-within > div {
        border-color: var(--accent-solid) !important; box-shadow: 0 0 0 1px var(--accent-solid); }
.stApp input, .stApp textarea { color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important; caret-color: var(--ink); }
.stApp input::placeholder, .stApp textarea::placeholder { color: var(--muted) !important; -webkit-text-fill-color: var(--muted) !important; opacity:.85; }
div[data-baseweb="select"] div, div[data-baseweb="select"] span { color: var(--ink) !important; }
div[data-baseweb="select"] svg { fill: var(--muted) !important; }
[data-testid="stNumberInput"] button { background: var(--input-bg) !important; color: var(--ink) !important;
        border-color: var(--input-border) !important; }
/* The dropdown list opens in a popup layer, so it gets its own rules. */
[data-baseweb="popover"] > div, [data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul {
        background: var(--card) !important; border-radius:12px; }
[data-baseweb="popover"] li { background: var(--card) !important; }
[data-baseweb="popover"] li, [data-baseweb="popover"] li * { color: var(--ink) !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: var(--nav-hover) !important; }
/* Radio buttons in the page (route strategy, connection point) */
div[role="radiogroup"] label:has(input:checked) > div:first-child {
        background-color: var(--accent-solid) !important; border-color: var(--accent-solid) !important; }
div[role="radiogroup"] label:not(:has(input:checked)) > div:first-child {
        background-color: var(--input-bg) !important; border-color: var(--input-border) !important; }

/* ---------- Charts, tables, expanders, alerts ---------- */
div[data-testid="stPlotlyChart"] { background: var(--card); border:1px solid var(--line); border-radius:18px;
        padding:.4rem; box-shadow:0 10px 28px rgba(15,30,54,.07); overflow:hidden; }
.table-wrap { overflow:auto; background: var(--card); border:1px solid var(--line); border-radius:14px;
              box-shadow:0 6px 18px rgba(15,30,54,.05); }
.data-table { width:100%; border-collapse:collapse; font-size:.9rem; color: var(--ink); }
.data-table th { position:sticky; top:0; text-align:left; padding:.6rem .85rem; font-weight:700;
                 background: var(--nav-hover); color: var(--ink); border-bottom:1px solid var(--line); }
.data-table td { padding:.5rem .85rem; color: var(--ink); border-bottom:1px solid var(--line); }
.data-table tbody tr:last-child td { border-bottom:none; }
.data-table tbody tr:hover td { background: var(--nav-hover); }
div[data-testid="stExpander"] { background: var(--card) !important; border:1px solid var(--line) !important; border-radius:14px; }
div[data-testid="stExpander"] details, div[data-testid="stExpander"] summary { background: transparent !important; }
div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary p,
div[data-testid="stExpander"] summary span { color: var(--ink) !important; }
div[data-testid="stAlert"] { border-radius:12px; }
"""


def theme_css(t):
    """Turn the active theme into CSS variables and return the full <style> block."""
    variables = {
        "ink": t["ink"], "muted": t["muted"], "line": t["line"], "card": t["card"],
        "bg": t["bg"], "sidebar": t["sidebar"], "sidebar-border": t["sidebar_border"],
        "hero": t["hero"], "accent": t["accent"], "accent-solid": t["accent_solid"],
        "btn": t["btn"], "btn-shadow": t["btn_shadow"], "badge": t["badge"], "badge2": t["badge2"],
        "pill-bg": t["pill_bg"], "pill-text": t["pill_text"],
        "input-bg": t["input_bg"], "input-border": t["input_border"],
        "nav-hover": t["nav_hover"], "nav-active": t["nav_active"],
        "nav-active-border": t["nav_active_border"], "nav-active-text": t["nav_active_text"],
        "hero-img": f'url("{HERO_OVERLAY}")',
    }
    root = ":root, .stApp {" + ";".join(f"--{k}:{v}" for k, v in variables.items()) + ";color-scheme:" + t["scheme"] + ";}"
    return "<style>" + FONT_IMPORT + "\n" + root + "\n" + BASE_CSS + "</style>"


# One injection for every theme (Light included), so all of them go through the same rules.
st.markdown(theme_css(current_theme()), unsafe_allow_html=True)


def metric_card(label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="small-muted">{note}</div></div>',
        unsafe_allow_html=True,
    )


def render_table(frame, max_height=420):
    """Theme-aware table (st.dataframe is drawn on a canvas, so CSS cannot recolour it)."""
    headers = "".join(f"<th>{html.escape(str(column))}</th>" for column in frame.columns)
    rows = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(value))}</td>" for value in row) + "</tr>"
        for row in frame.itertuples(index=False)
    )
    st.markdown(
        f'<div class="table-wrap" style="max-height:{max_height}px">'
        f'<table class="data-table"><thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table></div>',
        unsafe_allow_html=True,
    )


ICON_BODIES = {
    "train": '<rect x="5" y="3" width="14" height="14" rx="4"/><path d="M5 11h14"/><path d="M9 21l2-4M15 21l-2-4"/>'
             '<circle cx="9" cy="14" r=".7" fill="COLOR"/><circle cx="15" cy="14" r=".7" fill="COLOR"/>',
    "route": '<circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "network": '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/>'
               '<path d="M12 7.5V12M12 12l-5.5 5M12 12l5.5 5"/>',
}


def icon(name, color="#1D5FD1", size=22):
    """Inline SVG icon (not an emoji), delivered as a data-URI image."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="' + color + '" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        + ICON_BODIES[name].replace("COLOR", color) + "</svg>"
    )
    data = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" width="{size}" height="{size}" alt="">'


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
    t = current_theme()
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

    # All station dots and labels. Regular stations use the card colour and
    # interchanges use the text colour, so both stay visible on every theme.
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
            node_colors.append("#F0A52B" if name in route_stations else (t["ink"] if STATIONS[name].is_interchange else t["card"]))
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
        textposition=label_positions, textfont=dict(size=7 if readable else 8, color=t["ink"]),
        marker=dict(size=node_sizes, color=node_colors, line=dict(color=t["muted"], width=1.2)),
        hovertemplate="%{text}<extra></extra>", name="Stations",
    ))

    if highlight_path:
        first, last = highlight_path[0][0], highlight_path[-1][1]
        for name, color, label in [(first, "#15966A", "Start"), (last, "#D93445", "Destination")]:
            x, y = positions[name]
            figure.add_trace(go.Scatter(
                x=[x], y=[y], mode="markers+text", text=[label],
                textposition="bottom center", textfont=dict(color=t["ink"]),
                marker=dict(size=17, color=color, line=dict(color="white", width=2)),
                showlegend=False, hovertemplate=f"{label}: {name}<extra></extra>",
            ))

    figure.update_layout(
        height=height, margin=dict(l=8, r=8, t=12, b=8),
        paper_bgcolor=t["card"], plot_bgcolor=t["card"],
        font=dict(family="DM Sans", color=t["ink"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(color=t["ink"])),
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
            marker = (
                '<span class="dot start"></span>' if is_start
                else ('<span class="dot end"></span>' if is_destination else '<span class="dot mid"></span>')
            )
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
    st.markdown(
        f'<div class="brand"><span class="badge">{icon("train", "#FFFFFF", 22)}</span>'
        '<span class="brand-name">Cairo Metro</span></div>',
        unsafe_allow_html=True,
    )
    st.caption("Journey Planner · DSA Project")
    page = st.radio(
        "NAVIGATION",
        ["Home", "Journey Planner", "Station Explorer", "Network Statistics", "Network Optimization", "About"],
        label_visibility="visible",
    )
    st.divider()
    theme_index = st.session_state.get("ui_theme", 0) % len(THEMES)
    st.markdown(
        f"<span class='small-muted'>{THEMES[theme_index]['name']} theme · Cairo Metro network</span>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="display:flex;gap:.55rem;margin:.55rem 0 .35rem 0">'
        + "".join(
            f'<span title="{item["name"]}" style="width:18px;height:18px;border-radius:50%;background:{item["swatch"]};'
            f'outline:{"2px solid " + item["swatch"] if i == theme_index else "2px solid transparent"};outline-offset:3px"></span>'
            for i, item in enumerate(THEMES)
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    if st.button("Change lighting", key="ui_theme_btn", use_container_width=True):
        st.session_state.ui_theme = (theme_index + 1) % len(THEMES)
        st.rerun()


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
        st.markdown(f'<div class="soft-card"><div class="icon-badge">{icon("route", "#1D5FD1", 24)}</div><h3>Plan a journey</h3><p class="small-muted">Compare the fewest-stops route with the fastest journey.</p></div>', unsafe_allow_html=True)
    with cards[1]:
        st.markdown(f'<div class="soft-card"><div class="icon-badge">{icon("search", "#0EA5A4", 24)}</div><h3>Explore stations</h3><p class="small-muted">Search stations using the project Hash Table and browse the A–Z list.</p></div>', unsafe_allow_html=True)
    with cards[2]:
        st.markdown(f'<div class="soft-card"><div class="icon-badge">{icon("network", "#7C3AED", 24)}</div><h3>Optimize the network</h3><p class="small-muted">See the minimum spanning tree selected by Kruskal’s algorithm.</p></div>', unsafe_allow_html=True)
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

    t = current_theme()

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
        paper_bgcolor=t["card"],
        plot_bgcolor=t["card"],
        font=dict(
            family="DM Sans",
            size=14,
            color=t["ink"]
        ),
        xaxis=dict(
            title=None,
            showticklabels=True,
            tickfont=dict(
                family="DM Sans",
                size=13,
                color=t["ink"]
            ),
            showgrid=False
        ),
        yaxis=dict(
            title="Number of Stations",
            title_font=dict(
                family="DM Sans",
                size=14,
                color=t["muted"]
            ),
            tickfont=dict(
                family="DM Sans",
                size=12,
                color=t["muted"]
            ),
            gridcolor=t["line"],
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

    render_table(interchange_df)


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

    # ---------------------------------------------------------------------
    # Add a new station: Cost data + Stack + redrawn network graph
    # ---------------------------------------------------------------------
    from Stack import Stack
    from station import Station
    import station as station_module

    def add_new_station(line_name, at_start, name, minutes):
        """Add a station at the start/end of a line and rebuild the MST."""
        name = " ".join(str(name).split())
        if not name:
            raise ValueError("Enter a station name.")
        if name.casefold() in {n.casefold() for n in graph.get_nodes()}:
            raise ValueError("This station already exists.")
        minutes = int(minutes)
        route = LINE_ROUTES[line_name]
        neighbour = route[0] if at_start else route[-1]
        before = kruskal.total_cost()
        cost = _cost_module.get_cost(minutes) if hasattr(_cost_module, "get_cost") else minutes * COST_PER_MIN
        if at_start:
            route.insert(0, name)
            times.travel_times.setdefault(line_name, {})[(name, neighbour)] = minutes
            new_edge = _Edge(name, neighbour, line_name, minutes, cost)
        else:
            route.append(name)
            times.travel_times.setdefault(line_name, {})[(neighbour, name)] = minutes
            new_edge = _Edge(neighbour, name, line_name, minutes, cost)
        graph.add_node(name)
        graph.add_edge(new_edge)
        _refresh_cost_data()
        return {
            "name": name, "line": line_name, "at_start": at_start,
            "neighbour": neighbour, "minutes": minutes, "cost": cost,
            "before": before, "after": _cost_module.kruskal.total_cost(),
        }


    if "new_station_stack" not in st.session_state:
        st.session_state.new_station_stack = Stack()
    new_station_stack = st.session_state.new_station_stack

    st.divider()
    st.markdown("### Add a new station")
    st.caption("Every added station is pushed onto a Stack, and the network graph below is redrawn with it.")
    opt_c1, opt_c2, opt_c3, opt_c4 = st.columns([1.3, 1, 1.3, 1])
    with opt_c1: opt_line = st.selectbox("Metro line", list(LINE_ROUTES), key="opt_add_line")
    with opt_c2: opt_position = st.radio("Connection point", ["At beginning", "At end"], key="opt_add_position")
    with opt_c3: opt_name = st.text_input("New station name", key="opt_add_name")
    with opt_c4: opt_minutes = st.number_input("Travel time (min)", min_value=1, max_value=60, value=5, key="opt_add_minutes")
    if st.button("Add station", type="primary", key="opt_add_button"):
        try:
            opt_added = add_new_station(opt_line, opt_position == "At beginning", opt_name, opt_minutes)
        except ValueError as opt_err:
            st.error(str(opt_err))
        else:
            if opt_added["name"] not in STATIONS:
                opt_new_obj = Station(opt_added["name"])
                opt_new_obj.add_line(opt_line)
                opt_new_obj.is_interchange = False
                STATIONS[opt_added["name"]] = opt_new_obj
                station_module.stations.setdefault(opt_added["name"], opt_new_obj)
            new_station_stack.push(opt_added)
            st.session_state.opt_last_added = opt_added
            get_positions.clear()   # the layout must be recomputed with the new station
            st.rerun()

    opt_last = st.session_state.get("opt_last_added")
    if opt_last:
        st.success(f"{opt_last['name']} was added to {opt_last['line']} and pushed onto the Stack.")
        k1, k2, k3, k4 = st.columns(4)
        with k1: metric_card("MST COST BEFORE", opt_last["before"])
        with k2: metric_card("MST COST AFTER", opt_last["after"])
        with k3: metric_card("NEW CONNECTION COST", opt_last["cost"], f"{opt_last['minutes']} min × {COST_PER_MIN}")
        with k4: metric_card("STATIONS IN STACK", new_station_stack.size())

    if not new_station_stack.isEmpty():
        st.markdown("### Station Stack (top first)")
        for opt_index, opt_item in enumerate(reversed(new_station_stack.stack)):
            opt_tag = "TOP" if opt_index == 0 else f"#{new_station_stack.size() - opt_index}"
            st.markdown(
                f'<div class="route-step"><b>{html.escape(opt_item["name"])}</b> <span class="pill">{opt_tag}</span>'
                f'<div class="small-muted">{html.escape(opt_item["line"])} · {opt_item["minutes"]} min to '
                f'{html.escape(opt_item["neighbour"])} · cost {opt_item["cost"]}</div></div>',
                unsafe_allow_html=True,
            )
        st.markdown("### Metro network · new stations highlighted")
        opt_figure = draw_network(readable=True)
        opt_positions = get_positions(readable=True)
        for opt_item in new_station_stack.stack:
            if opt_item["name"] in opt_positions:
                opt_x, opt_y = opt_positions[opt_item["name"]]
                opt_figure.add_trace(go.Scatter(
                    x=[opt_x], y=[opt_y], mode="markers+text", text=["New"],
                    textposition="bottom center", textfont=dict(color=current_theme()["ink"]),
                    marker=dict(size=17, color="#1677D2", line=dict(color="white", width=2)),
                    showlegend=False, hovertemplate=f"New station: {opt_item['name']}<extra></extra>",
                ))
        st.plotly_chart(opt_figure, use_container_width=True, config={"displayModeBar": False})

    with st.expander("Selected MST connections (Cost data)"):
        opt_rows = [
            {"From": e.src, "To": e.dest, "Line": getattr(e, "line", ""), "Cost": e.construction_cost}
            for e in kruskal.edges()
        ]
        render_table(pd.DataFrame(opt_rows))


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
    st.write("- Farida Montasser Ebrahim")
    st.write("- Nardine Hany Ghetas")
    st.write("- Noura Emad Hamdy")
    st.caption("Built with Python and Streamlit for the ELE331 project.")
