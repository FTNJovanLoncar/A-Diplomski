from unittest import result

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import osmnx as ox
from pydantic import BaseModel
from typing import List
import random
import networkx as nx
from sklearn.cluster import KMeans
import math
import random
import time
from collections import deque
from datetime import datetime


import os

BASE_DIR = os.path.dirname(__file__)

before_png = os.path.join(BASE_DIR, "network_before_failure.png")
after_png = os.path.join(BASE_DIR, "network_after_failure.png")
pdf_file = os.path.join(BASE_DIR, "network_failure_report.pdf")
csv_file = os.path.join(BASE_DIR, "network_failure_report.csv")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv

from fastapi.responses import FileResponse
from reportlab.lib import colors

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)

app = FastAPI()

class Consumer(BaseModel):
    lat: float
    lng: float


consumers = []
automatic_substations = []
manual_substations = []
buildings_data = []
network_graph = nx.Graph()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#---------------------------------------------------------------------


@app.get("/")
def root():
    return {"message": "Python backend radi!"}

@app.get("/map")
def get_map():
    G = ox.graph_from_place("Novi Sad, Serbia", network_type="drive")
    nodes, edges = ox.graph_to_gdfs(G)

    return {
        "nodes": len(nodes),
        "edges": len(edges)
    }

#---------------------------------------------------------------------

@app.post("/consumer")
def add_consumer(consumer: Consumer):

    consumer_type = random.choice([
        "house",
        "building",
        "shop"
    ])

    if consumer_type == "house":
        surface_area = random.randint(60, 180)
        power_kw = round(surface_area * 0.08, 2)

    elif consumer_type == "building":
        surface_area = random.randint(300, 1500)
        power_kw = round(surface_area * 0.12, 2)

    else:  # shop
        surface_area = random.randint(80, 400)
        power_kw = round(surface_area * 0.15, 2)

    consumer_data = {
        "id": len(consumers) + 1,
        "lat": consumer.lat,
        "lng": consumer.lng,
        "type": consumer_type,
        "surface_area": surface_area,
        "power_kw": power_kw
    }

    consumers.append(consumer_data)

    return consumer_data


@app.get("/consumers")
def get_consumers():
    return consumers


#---------------------------------------------------------------------


# =====================================================
# AUTOMATSKO GENERISANJE TRAFOSTANICA
# =====================================================

@app.post("/generate-substations")
def generate_substations():

    global automatic_substations
    automatic_substations = []

    if len(buildings_data) < 1:
        return {
            "error": "Nema zgrada"
        }

    coordinates = [
        [b["lat"], b["lng"]]
        for b in buildings_data
    ]

    total_power = sum(
        b["power_kw"]
        for b in buildings_data
    )

    # rezerva mreže
    safety_factor = 1.25

    required_power = (
        total_power *
        safety_factor
    )

    # prosečna TS
    average_capacity = 750

    # kriterijum po broju objekata
    k_by_count = max(
        1,
        math.ceil(
            len(buildings_data) / 10
        )
    )

    # kriterijum po snazi
    k_by_power = max(
        1,
        math.ceil(
            required_power /
            average_capacity
        )
    )

    # uzmi veći broj
    k = max(
        k_by_count,
        k_by_power
    )

    # ne može više TS nego zgrada
    k = min(
        k,
        len(buildings_data)
    )

    print("Total power:", total_power)
    print("Required TS:", k)

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    model.fit(coordinates)

    centers = (
        model.cluster_centers_
    )

    for i, center in enumerate(
    centers):

        cluster_buildings = [
            b
            for idx, b in enumerate(
                buildings_data
            )
            if model.labels_[idx] == i
        ]

        cluster_load = sum(
            b["power_kw"]
            for b in cluster_buildings
        )

        required_capacity = (
            cluster_load * 1.20
        )

        available_capacities = [
            250,
            400,
            630,
            1000
        ]

        selected_capacity = next(
            (
                cap
                for cap in
                available_capacities
                if cap >=
                required_capacity
            ),
            1000
        )

        automatic_substations.append({
            "id": i + 1,

            "lat":
                float(center[0]),

            "lng":
                float(center[1]),

            "capacity_kw":
                selected_capacity,

            "current_load_kw":
                cluster_load,

            "consumer_count":
                len(
                    cluster_buildings
                ),

            "status":
                "normal",

            "offline":
                False,

            "manual":
                False
        })

    return automatic_substations


# =====================================================
# MANUAL DODAVANJE TRAFOSTANICE
# =====================================================

@app.post("/manual-substation")
def add_manual_substation(
    data: dict
):

    global manual_substations

    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return {
            "error":
                "Nedostaju koordinate"
        }

    substation = {

        "id":
            len(
                manual_substations
            ) + 1,

        "lat":
            lat,

        "lng":
            lng,

        "capacity_kw":
            630,

        "current_load_kw":
            0,

        "consumer_count":
            0,

        "status":
            "normal",

        "offline":
            False,

        "manual":
            True
    }

    manual_substations.append(
        substation
    )

    return substation


# =====================================================
# VRATI OBE LISTE
# =====================================================

@app.get("/substations")
def get_substations():

    return {
        "automatic":
            automatic_substations,

        "manual":
            manual_substations
    }



@app.post("/toggle-substation/{mode}/{station_id}")
def toggle_substation(
    mode: str,
    station_id: int
):

    if mode == "automatic":
        substations = automatic_substations

    elif mode == "manual":
        substations = manual_substations

    else:
        return {
            "error":
                "Nepoznat mode"
        }

    station = next(
        (
            s for s in substations
            if s["id"] == station_id
        ),
        None
    )

    if not station:
        return {
            "error":
                "Trafostanica nije pronađena"
        }

    station["offline"] = (
        not station["offline"]
    )

    if station["offline"]:
        station["status"] = "offline"

    else:
        station["status"] = "normal"

    return station

@app.post("/random-outage/{mode}")
def random_outage(
    mode: str
):

    if mode == "automatic":
        substations = (
            automatic_substations
        )

    elif mode == "manual":
        substations = (
            manual_substations
        )

    else:
        return {
            "error":
                "Nepoznat mode"
        }

    # samo aktivne TS
    active_stations = [

        s for s in substations

        if not s.get(
            "offline",
            False
        )
    ]

    if len(
        active_stations
    ) == 0:

        return {
            "error":
                "Sve trafostanice su ugašene"
        }

    station = random.choice(
        active_stations
    )

    station[
        "offline"
    ] = True

    station[
        "status"
    ] = "offline"

    return {
        "message":
            "Random outage",

        "station":
            station
    }


@app.post("/restore-substations/{mode}")
def restore_substations(
    mode: str
):

    if mode == "automatic":
        substations = (
            automatic_substations
        )

    elif mode == "manual":
        substations = (
            manual_substations
        )

    else:
        return {
            "error":
                "Nepoznat mode"
        }

    for station in substations:

        station[
            "offline"
        ] = False

        station[
            "status"
        ] = "normal"

    return {
        "message":
            "Sve trafostanice vraćene"
    }


##---------------------------------------------------------------------

@app.get("/network/{mode}")
def generate_network(
    mode: str
):

    connections = []
    global network_graph
    network_graph.clear()

    # izbor tipa trafostanica
    if mode == "automatic":
        substations = (
            automatic_substations
        )

    elif mode == "manual":
        substations = (
            manual_substations
        )

    else:
        return {
            "error":
                "Nepoznat mode"
        }

    if len(substations) == 0:
        return {
            "connections": [],
            "substations": []
        }

    # reset opterećenja
    for station in substations:

        if station.get(
            "offline",
            False
        ):
            continue

        network_graph.add_node(
            f"TS_{station['id']}",
            type="substation",
            lat=station["lat"],
            lng=station["lng"],
            capacity_kw=
                station[
                    "capacity_kw"
                ]
        )

        station[
            "current_load_kw"
        ] = 0

        station[
            "consumer_count"
        ] = 0

    print("BUILDINGS DATA:")
    print(buildings_data)

    # povezivanje zgrada
    for building in buildings_data:

        network_graph.add_node(
        f"B_{building['id']}",
        type="building",
        power_kw=
            building[
                "power_kw"
            ]
        )

        # -------------------------------------------------
        # povezivanje trafostanica međusobno
        # -------------------------------------------------

        substation_connections = []

        max_distance = 0.0025

        for i in range(len(substations)):

            for j in range(i + 1, len(substations)):

                s1 = substations[i]
                s2 = substations[j]

                distance = math.sqrt(
                    (s1["lat"] - s2["lat"]) ** 2 +
                    (s1["lng"] - s2["lng"]) ** 2
                )

                # poveži samo bliske trafostanice
                if distance <= max_distance:

                    # dodaj edge u graph
                    network_graph.add_edge(
                        f"TS_{s1['id']}",
                        f"TS_{s2['id']}",
                        weight=distance,
                        line_type="substation"
                    )

                    # za frontend crtanje
                    substation_connections.append({
                        "from": {
                            "lat": s1["lat"],
                            "lng": s1["lng"]
                        },

                        "to": {
                            "lat": s2["lat"],
                            "lng": s2["lng"]
                        },

                        "distance": distance
                    })


        nearest_substation = None
        shortest_distance = (
            float("inf")
        )

        for station in substations:

            distance = math.sqrt(
                (
                    building["lat"]
                    - station["lat"]
                ) ** 2
                +
                (
                    building["lng"]
                    - station["lng"]
                ) ** 2
            )

            if (
                distance
                < shortest_distance
            ):
                shortest_distance = (
                    distance
                )

                nearest_substation = (
                    station
                )

        if nearest_substation is None:
            continue

        # update load
        nearest_substation[
            "current_load_kw"
        ] += building[
            "power_kw"
        ]

        nearest_substation[
            "consumer_count"
        ] += 1

        network_graph.add_edge(
        f"B_{building['id']}",
        f"TS_{nearest_substation['id']}",
        weight=shortest_distance
        )

        print(
            "ADDING:",
            building["power_kw"],
            "to station",
            nearest_substation["id"]
        )

        # kreiranje veze
        connections.append({

            "building_id":
                building["id"],

            "substation_id":
                nearest_substation[
                    "id"
                ],

            "consumer": {
                "lat":
                    building["lat"],

                "lng":
                    building["lng"]
            },

            "substation": {
                "lat":
                    nearest_substation[
                        "lat"
                    ],

                "lng":
                    nearest_substation[
                        "lng"
                    ]
            }
        })

    # status trafostanica
    for station in substations:

        load_percent = (
            station[
                "current_load_kw"
            ]
            /
            station[
                "capacity_kw"
            ]
        ) * 100

        if load_percent < 70:

            station[
                "status"
            ] = "normal"

        elif load_percent < 100:

            station[
                "status"
            ] = "high"

        else:

            station[
                "status"
            ] = (
                "overloaded"
            )

    print("FINAL SUBSTATIONS:")
    for s in substations:
        print(s)

    return {
        "connections":
            connections,

        "substation_connections":
            substation_connections,

        "substations":
            substations
    }

##---------------------------------------------------------------------



@app.get("/compare-networks")
def compare_networks():

    def calculate_metrics(
        substations,
        connections
    ):

        if len(substations) == 0:
            return {}

        overloaded = 0
        total_load = 0
        total_distance = 0

        for station in substations:

            total_load += (
                station[
                    "current_load_kw"
                ]
            )

            if (
                station["status"]
                == "overloaded"
            ):
                overloaded += 1

        for c in connections:

            distance = math.sqrt(
                (
                    c["consumer"]["lat"]
                    -
                    c["substation"]["lat"]
                ) ** 2
                +
                (
                    c["consumer"]["lng"]
                    -
                    c["substation"]["lng"]
                ) ** 2
            )

            total_distance += (
                distance
            )

        avg_distance = 0

        if len(connections) > 0:
            avg_distance = (
                total_distance
                /
                len(connections)
            )

        return {

            "substation_count":
                len(substations),

            "total_load_kw":
                round(
                    total_load,
                    2
                ),

            "average_load_kw":
                round(
                    total_load
                    /
                    len(substations),
                    2
                ),

            "overloaded_count":
                overloaded,

            "average_distance":
                round(
                    avg_distance,
                    6
                ),

            "max_load_kw":
                max(
                    s[
                        "current_load_kw"
                    ]
                    for s
                    in substations
                )
        }

    auto_result = (
        generate_network(
            "automatic"
        )
    )

    manual_result = (
        generate_network(
            "manual"
        )
    )

    return {
        "automatic":
            calculate_metrics(
                auto_result[
                    "substations"
                ],
                auto_result[
                    "connections"
                ]
            ),

        "manual":
            calculate_metrics(
                manual_result[
                    "substations"
                ],
                manual_result[
                    "connections"
                ]
            )
    }


@app.get("/buildings")
def get_buildings():

    return buildings_data



##---------------------------------------------------------------------

@app.post("/buildings")
def get_buildings(region: dict):

    north = region["north"]
    south = region["south"]
    east = region["east"]
    west = region["west"]

    # zaštita od nevalidnog pravougaonika
    if (
        north <= south
        or east <= west
        or abs(north - south) < 0.00001
        or abs(east - west) < 0.00001
    ):
        return []

    tags = {"building": True}

    try:
        buildings = ox.features_from_bbox(
            bbox=(west, south, east, north),
            tags=tags
        )

        result = []

        for idx, (_, building) in enumerate(
            buildings.iterrows()
        ):

            try:
                geometry = building.geometry

                if geometry is None:
                    continue

                # centroid
                center = geometry.centroid

                # gruba površina
                area = round(
                    geometry.area * 10000000000,
                    2
                )

                # broj spratova
                # tip zgrade
                building_type = building.get(
                    "building",
                    "unknown"
                )

                # broj spratova
                levels = None

                # 1. pokušaj building:levels
                osm_levels = building.get(
                    "building:levels"
                )

                if osm_levels:
                    try:
                        levels = int(
                            float(osm_levels)
                        )
                    except:
                        levels = None

                # 2. pokušaj preko visine
                if levels is None:
                    osm_height = building.get(
                        "height"
                    )

                    if osm_height:
                        try:
                            height_value = str(
                                osm_height
                            ).replace(
                                "m", ""
                            ).strip()

                            height_m = float(
                                height_value
                            )

                            levels = max(
                                1,
                                round(height_m / 3)
                            )

                        except:
                            levels = None

                # 3. heuristika po tipu objekta
                if levels is None:

                    if building_type in [
                        "house",
                        "detached",
                        "bungalow",
                    ]:
                        levels = random.randint(
                            1, 2
                        )

                    elif building_type in [
                        "apartments",
                        "residential",
                    ]:
                        levels = random.randint(
                            3, 8
                        )

                    elif building_type in [
                        "commercial",
                        "office",
                        "retail",
                    ]:
                        levels = random.randint(
                            1, 5
                        )

                    elif building_type in [
                        "industrial",
                        "warehouse",
                    ]:
                        levels = 1

                    else:
                        levels = random.randint(
                            1, 3
                        )

                # finalna visina
                height = levels * 3

                

                power_kw = round(
                    area * levels * 0.08,
                    2
                )

                result.append({
                    "id": idx + 1,
                    "lat": center.y,
                    "lng": center.x,
                    "surface_area": area,
                    "levels": levels,
                    "height": height,
                    "type": building_type,
                    "power_kw": power_kw,
                    "base_power_kw": power_kw
                })

            except Exception as e:
                print(
                    "Building error:",
                    e
                )

        global buildings_data
        buildings_data = result

        return result
    except Exception as e:
        print(
            "OSMNX ERROR:",
            e
        )

        return []
    



@app.post("/random-load-increase")
def random_load_increase():

    if len(
        buildings_data
    ) == 0:

        return {
            "error":
                "Nema zgrada"
        }

    building = random.choice(
        buildings_data
    )

    increase = (
        building[
            "base_power_kw"
        ] * 0.5
    )

    building[
        "power_kw"
    ] += increase

    building[
        "power_kw"
    ] = round(
        building[
            "power_kw"
        ],
        2
    )

    return {

        "message":
            "Load increased",

        "building":
            building
    }


@app.post("/reset-loads")
def reset_loads():

    for building in buildings_data:

        building[
            "power_kw"
        ] = building[
            "base_power_kw"
        ]

    return {
        "message":
            "Loads reset"
    }


##---------------------------------------------------------------------


@app.get("/graph-info")
def graph_info():

    n = network_graph.number_of_nodes()
    e = network_graph.number_of_edges()

    if n <= 1:
        return {
            "nodes": n,
            "edges": e,
            "connected": True if n == 1 else False,
            "components": n
        }

    return {
        "nodes": n,
        "edges": e,
        "connected": nx.is_connected(network_graph),
        "components": nx.number_connected_components(network_graph)
    }

##---------------------------------------------------------------------



@app.get("/analysis/dfs")
def analyze_dfs():

    if (
        network_graph
        .number_of_nodes()
        == 0
    ):
        return {
            "error":
                "Mreža nije generisana"
        }

    start_time = (
        time.perf_counter()
    )

    visited = set()

    traversal_order = []

    max_depth = 0

    # uzmi prvi node
    start_node = list(
        network_graph.nodes
    )[0]

    def dfs(
        node,
        depth=0
    ):

        nonlocal max_depth

        visited.add(
            node
        )

        traversal_order.append(
            node
        )

        max_depth = max(
            max_depth,
            depth
        )

        for neighbor in (
            network_graph
            .neighbors(node)
        ):

            if (
                neighbor
                not in visited
            ):

                dfs(
                    neighbor,
                    depth + 1
                )

    # pokreni DFS
    dfs(start_node)

    execution_time = (
        time.perf_counter()
        -
        start_time
    ) * 1000

    total_nodes = (
        network_graph
        .number_of_nodes()
    )

    isolated_nodes = [

        node

        for node in
        network_graph.nodes()

        if node
        not in visited
    ]

    reachability = round(
        (
            len(visited)
            /
            total_nodes
        ) * 100,
        2
    )

    return {

        "algorithm":
            "DFS",

        "connected":
            len(visited)
            ==
            total_nodes,

        "components":
            nx
            .number_connected_components(
                network_graph
            ),

        "visited_nodes":
            len(visited),

        "total_nodes":
            total_nodes,

        "reachability_percent":
            reachability,

        "execution_time_ms":
            round(
                execution_time,
                4
            ),

        "max_depth":
            max_depth,

        "traversal_order":
            traversal_order,

        "isolated_nodes":
            isolated_nodes
    }







##---------------------------------------------------------------------



@app.get("/analysis/bfs")
def analyze_bfs():

    if network_graph.number_of_nodes() == 0:
        return {
            "error": "Mreža nije generisana"
        }

    start_time = time.perf_counter()

    visited = set()
    traversal_order = []

    max_level = 0

    start_node = list(network_graph.nodes)[0]

    queue = deque()
    queue.append((start_node, 0))

    visited.add(start_node)

    while queue:

        node, level = queue.popleft()

        traversal_order.append(node)
        max_level = max(max_level, level)

        for neighbor in network_graph.neighbors(node):

            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, level + 1))

    execution_time = (time.perf_counter() - start_time) * 1000

    total_nodes = network_graph.number_of_nodes()

    isolated_nodes = [
        node for node in network_graph.nodes()
        if node not in visited
    ]

    reachability = round(
        (len(visited) / total_nodes) * 100,
        2
    )

    return {

        "algorithm": "BFS",

        "connected": len(visited) == total_nodes,

        "components": nx.number_connected_components(network_graph),

        "visited_nodes": len(visited),

        "total_nodes": total_nodes,

        "reachability_percent": reachability,

        "execution_time_ms": round(execution_time, 4),

        "max_level": max_level,

        "traversal_order": traversal_order,

        "isolated_nodes": isolated_nodes
    }



##---------------------------------------------------------------------



@app.get("/analysis/mst")
def analyze_mst():

    if network_graph.number_of_nodes() == 0:
        return {
            "error":
                "Mreža nije generisana"
        }

    start_time = (
        time.perf_counter()
    )

    # napravi MST
    mst_graph = nx.minimum_spanning_tree(
        network_graph,
        weight="weight"
    )

    end_time = (
        time.perf_counter()
    )

    execution_time_ms = round(
        (
            end_time -
            start_time
        ) * 1000,
        4
    )

    total_weight = round(
        sum(
            edge[2].get(
                "weight",
                0
            )
            for edge in mst_graph.edges(
                data=True
            )
        ),
        6
    )

    disconnected = (
        not nx.is_connected(
            network_graph
        )
        if network_graph.number_of_nodes() > 1
        else False
    )

    return {

        "algorithm":
            "MST",

        "connected":
            nx.is_connected(
                mst_graph
            )
            if mst_graph.number_of_nodes() > 1
            else True,

        "original_nodes":
            network_graph.number_of_nodes(),

        "original_edges":
            network_graph.number_of_edges(),

        "mst_nodes":
            mst_graph.number_of_nodes(),

        "mst_edges":
            mst_graph.number_of_edges(),

        "components":
            nx.number_connected_components(
                mst_graph
            ),

        "total_weight":
            total_weight,

        "removed_edges":
            (
                network_graph.number_of_edges()
                -
                mst_graph.number_of_edges()
            ),

        "execution_time_ms":
            execution_time_ms,

        "disconnected_before":
            disconnected,

        "edges": [

            {
                "source":
                    u,

                "target":
                    v,

                "weight":
                    round(
                        data.get(
                            "weight",
                            0
                        ),
                        6
                    )
            }

            for (
                u,
                v,
                data
            )
            in mst_graph.edges(
                data=True
            )
        ]
    }



##---------------------------------------------------------------------



@app.get("/export-report")
def export_report():

    pdf_file = "network_report.pdf"
    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    h1 = styles["Heading1"]
    normal = styles["Normal"]

    elements = []

    # ==================================
    # HEADER
    # ==================================

    elements.append(
        Paragraph(
    "Izveštaj o analizi Smart Grid elektroenergetske mreže",
    title_style
)
    )

    elements.append(
        Paragraph(
    datetime.now().strftime(
        "Datum generisanja: %d.%m.%Y %H:%M:%S"
    ),
    normal
)
    )

    elements.append(Spacer(1, 20))

    # ==================================
    # NETWORK OVERVIEW
    # ==================================

    total_load = sum(b["power_kw"] for b in buildings_data) if buildings_data else 0

    overloaded_count = len([
        s for s in automatic_substations
        if s.get("status") == "overloaded"
    ])

    offline_count = len([
        s for s in automatic_substations
        if s.get("offline")
    ])

    elements.append(Paragraph("1. Pregled mreže", h1))

    overview_data = [
        ["Parametar", "Vrednost"],
        ["Broj objekata", len(buildings_data)],
        ["Broj trafostanica", len(automatic_substations)],
        ["Ukupno opterecenje (kW)", round(total_load, 2)],
        ["Preopterecene trafostanice", overloaded_count],
        ["Iskljucene trafostanice", offline_count]
    ]

    overview_table = Table(overview_data, colWidths=[260, 180])

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))

    elements.append(overview_table)
    elements.append(Spacer(1, 20))

    # ==================================
    # BUILDING ANALYTICS
    # ==================================

    elements.append(Paragraph("2. Analiza objekata", h1))

    if buildings_data:

        avg_power = total_load / len(buildings_data)
        total_surface = sum(b["surface_area"] for b in buildings_data)
        avg_height = sum(b["height"] for b in buildings_data) / len(buildings_data)

    else:
        avg_power = total_surface = avg_height = 0

    building_stats = [
        ["Parametar", "Vrednost"],
        ["Prosecna potrošnja (kW)", round(avg_power, 2)],
        ["Ukupna površina (m²)", round(total_surface, 2)],
        ["Prosecna visina (m)", round(avg_height, 2)]
    ]

    building_table = Table(building_stats, colWidths=[260, 180])

    building_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))

    elements.append(building_table)
    elements.append(Spacer(1, 20))


    # ==================================
    # SUBSTATION ANALYTICS
    # ==================================

    elements.append(Paragraph("3. Analiza trafostanica", h1))

    total_capacity = sum(
        s.get("capacity_kw", 0)
        for s in automatic_substations
    )

    total_sub_load = sum(
        s.get("current_load_kw", 0)
        for s in automatic_substations
    )

    utilization = (
        (total_sub_load / total_capacity) * 100
        if total_capacity > 0 else 0
    )

    overloaded_ts = [
        s for s in automatic_substations
        if s.get("current_load_kw", 0)
        > s.get("capacity_kw", 1)
    ]

    avg_consumers = (
        sum(s.get("consumer_count", 0) for s in automatic_substations)
        / len(automatic_substations)
        if automatic_substations else 0
    )

    substation_summary = [
        ["Parametar", "Vrednost"],
        ["Ukupan broj trafostanica", len(automatic_substations)],
        ["Ukupan instalisan kapacitet (kW)", round(total_capacity, 2)],
        ["Ukupno opterecenje (kW)", round(total_sub_load, 2)],
        ["Stepen iskorišcenosti (%)", round(utilization, 2)],
        ["Broj preopterecenih trafostanica", len(overloaded_ts)],
        ["Prosecan broj potrošaca po TS", round(avg_consumers, 2)]
    ]

    substation_summary_table = Table(
        substation_summary,
        colWidths=[260, 180]
    )

    substation_summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))

    elements.append(substation_summary_table)
    elements.append(Spacer(1, 20))



    # ==================================
    # DFS ANALYSIS
    # ==================================

    elements.append(Paragraph("4. DFS analiza", h1))

    try:
        dfs = analyze_dfs()

        dfs_data = [
            ["Parametar", "Vrednost"],
            ["Poseceni cvorovi", dfs["visited_nodes"]],
            ["Ukupan broj cvorova", dfs["total_nodes"]],
            ["Dostupnost mreže (%)", dfs["reachability_percent"]],
            ["Maksimalna dubina", dfs["max_depth"]],
            ["Broj povezanih komponenti", dfs["components"]],
            ["Vreme izvršavanja (ms)", dfs["execution_time_ms"]]
        ]

    except:
        dfs_data = [["DFS analiza", "Nije dostupna"]]

    dfs_table = Table(dfs_data, colWidths=[260, 180])

    dfs_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ]))

    elements.append(dfs_table)
    elements.append(Spacer(1, 20))

    # ==================================
    # BFS ANALYSIS
    # ==================================

    elements.append(Paragraph("5. BFS analiza", h1))

    try:
        bfs = analyze_bfs()

        bfs_data = [
            ["Parametar", "Vrednost"],
            ["Poseceni cvorovi", bfs["visited_nodes"]],
            ["Ukupan broj cvorova", bfs["total_nodes"]],
            ["Dostupnost mreže (%)", bfs["reachability_percent"]],
            ["Maksimalni nivo", bfs["max_level"]],
            ["Broj povezanih komponenti", bfs["components"]],
            ["Vreme izvršavanja (ms)", bfs["execution_time_ms"]]
        ]

    except:
        bfs_data = [["BFS analiza", "Nije dostupna"]]

    bfs_table = Table(bfs_data, colWidths=[260, 180])

    bfs_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ]))

    elements.append(bfs_table)
    elements.append(Spacer(1, 20))

    # ==================================
    # MST ANALYSIS
    # ==================================

    elements.append(Paragraph("6. MST analiza", h1))

    try:
        mst = analyze_mst()

        mst_data = [
            ["Parametar", "Vrednost"],
            ["MST cvorovi", mst["mst_nodes"]],
            ["MST ivice", mst["mst_edges"]],
            ["Originalne ivice", mst["original_edges"]],
            ["Uklonjene ivice", mst["removed_edges"]],
            ["Total Weight", mst["total_weight"]],
            ["Execution Time (ms)", mst["execution_time_ms"]]
        ]

    except:
        mst_data = [["MST analiza", "Nije dostupna"]]

    mst_table = Table(mst_data, colWidths=[260, 180])

    mst_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ]))

    elements.append(mst_table)
    elements.append(Spacer(1, 20))

    # ==================================
    # FINAL ASSESSMENT
    # ==================================

    elements.append(Paragraph("7. Ocena stanja mreže", h1))

    assessment = ""

    if overloaded_count == 0:
        assessment = (
            "Mreža funkcioniše u dozvoljenim granicama opterecenja. "
            "Nisu detektovane preopterecene trafostanice."
        )
    else:
        assessment = (
            f"Detektovano je {overloaded_count} preopterecenih trafostanica. "
            "Preporucuje se optimizacija mreže i preraspodela opterecenja."
    )

    elements.append(Paragraph(assessment, normal))

    elements.append(Spacer(1, 20))

    # ==================================
    # RECOMMENDATIONS
    # ==================================

    elements.append(
    Paragraph("8. Preporuke", h1)
)

    recommendations = [
        "Kontinuirano pratiti opterecenje trafostanica.",
        "Optimizovati raspodelu opterecenja primenom klaster analize.",
        "Poboljšati povezanost mreže korišcenjem MST algoritma.",
        "Koristiti BFS analizu za procenu dostupnosti mreže.",
        "Koristiti DFS analizu za ispitivanje strukture i povezanosti mreže."
    ]

    for r in recommendations:
        elements.append(Paragraph(f"• {r}", normal))

    # BUILD PDF
    doc.build(elements)

    return FileResponse(
        pdf_file,
        media_type="application/pdf",
        filename="network_report.pdf"
    )


##---------------------------------------------------------------------

@app.get("/export-network-failure-report")
def export_network_failure_report():

    

    if network_graph.number_of_nodes() == 0:
        return {
            "error": "Mreža nije generisana"
        }
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    before_png = f"network_before_failure_{timestamp}.png"
    after_png = f"network_after_failure_{timestamp}.png"
    pdf_file = f"network_failure_report_{timestamp}.pdf"
    csv_file = f"network_failure_report_{timestamp}.csv"
    # ==========================
    # STANJE PRE KVARA
    # ==========================

    before_nodes = network_graph.number_of_nodes()

    before_edges = network_graph.number_of_edges()

    before_components = (
        nx.number_connected_components(
            network_graph
        )
    )

    before_connected = (
        nx.is_connected(network_graph)
        if before_nodes > 1
        else True
    )

    # ==========================
    # PRONAĐI TS SA
    # NAJVEĆIM OPTEREĆENJEM
    # ==========================

    if len(automatic_substations) == 0:
        return {
            "error": "Nema trafostanica"
        }

    failed_station = max(
        automatic_substations,
        key=lambda s:
        s["current_load_kw"]
    )

    failed_node = (
        f"TS_{failed_station['id']}"
    )

    # ==========================
    # KOPIJA GRAFA
    # ==========================

    failed_graph = (
        network_graph.copy()
    )

    if failed_graph.has_node(
        failed_node
    ):
        failed_graph.remove_node(
            failed_node
        )

    # ==========================
    # STANJE POSLE KVARA
    # ==========================

    after_nodes = (
        failed_graph.number_of_nodes()
    )

    after_edges = (
        failed_graph.number_of_edges()
    )

    after_components = (
        nx.number_connected_components(
            failed_graph
        )
        if after_nodes > 0
        else 0
    )

    after_connected = (
        nx.is_connected(
            failed_graph
        )
        if after_nodes > 1
        else True
    )

    # ==========================
    # CSV EXPORT
    # ==========================

    csv_file = (
        "network_failure_report.csv"
    )

    with open(
        csv_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(
            file,
            delimiter=";"
        )

        writer.writerow([
            "Stanje",
            "Broj cvorova",
            "Broj grana",
            "Komponente",
            "Povezana mreza"
        ])

        writer.writerow([
            "Pre kvara",
            before_nodes,
            before_edges,
            before_components,
            before_connected
        ])

        writer.writerow([
            "Posle kvara",
            after_nodes,
            after_edges,
            after_components,
            after_connected
        ])

    # ==========================
    # GRAFIK PRE KVARA
    # ==========================

    plt.figure(figsize=(8, 6))

    # nodes
    building_nodes = [n for n in network_graph.nodes if n.startswith("B_")]
    substation_nodes = [n for n in network_graph.nodes if n.startswith("TS_")]

    # edges
    b_ts_edges = []
    ts_ts_edges = []

    for u, v, d in network_graph.edges(data=True):

        if u.startswith("B_") or v.startswith("B_"):
            b_ts_edges.append((u, v))
        else:
            ts_ts_edges.append((u, v))

    pos = nx.spring_layout(network_graph, seed=42)

    # ZGRADE - PLAVE
    nx.draw_networkx_nodes(
        network_graph,
        pos,
        nodelist=building_nodes,
        node_color="blue",
        node_size=30
    )

    # TRAFOSTANICE - ZELENE
    nx.draw_networkx_nodes(
        network_graph,
        pos,
        nodelist=substation_nodes,
        node_color="green",
        node_size=80
    )

    # VEZE B - TS (CRNE)
    nx.draw_networkx_edges(
        network_graph,
        pos,
        edgelist=b_ts_edges,
        edge_color="black",
        width=1
    )

    # VEZE TS - TS (PLAVE)
    nx.draw_networkx_edges(
        network_graph,
        pos,
        edgelist=ts_ts_edges,
        edge_color="blue",
        width=2
    )

    plt.title("Mreza pre ispada trafostanice")
    plt.axis("off")

    plt.savefig(before_png, bbox_inches="tight")
    plt.close()

    # ==========================
    # GRAFIK POSLE KVARA
    # ==========================

    plt.figure(figsize=(8, 6))

    building_nodes = [n for n in failed_graph.nodes if n.startswith("B_")]
    substation_nodes = [n for n in failed_graph.nodes if n.startswith("TS_")]

    b_ts_edges = []
    ts_ts_edges = []

    for u, v, d in failed_graph.edges(data=True):

        if u.startswith("B_") or v.startswith("B_"):
            b_ts_edges.append((u, v))
        else:
            ts_ts_edges.append((u, v))

    pos = nx.spring_layout(failed_graph, seed=42)

    nx.draw_networkx_nodes(
        failed_graph,
        pos,
        nodelist=building_nodes,
        node_color="blue",
        node_size=30
    )

    nx.draw_networkx_nodes(
        failed_graph,
        pos,
        nodelist=substation_nodes,
        node_color="green",
        node_size=80
    )

    nx.draw_networkx_edges(
        failed_graph,
        pos,
        edgelist=b_ts_edges,
        edge_color="black",
        width=1
    )

    nx.draw_networkx_edges(
        failed_graph,
        pos,
        edgelist=ts_ts_edges,
        edge_color="blue",
        width=2
    )

    plt.title(f"Mreza posle ispada TS {failed_station['id']}")
    plt.axis("off")

    plt.savefig(after_png, bbox_inches="tight")
    plt.close()

    # ==========================
    # PDF EXPORT
    # ==========================

    pdf_file = "network_failure_report.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    title = styles["Title"]
    h1 = styles["Heading1"]
    normal = styles["Normal"]

    elements = []

    # HEADER
    elements.append(
        Paragraph("Network Failure Analysis Report", title)
    )

    elements.append(
        Paragraph(
            f"Failed Substation TS {failed_station['id']}",
            h1
        )
    )

    elements.append(Spacer(1, 10))

    # ==========================
    # SUMMARY TABLE
    # ==========================

    summary_data = [
        ["Metric", "Before", "After"],
        ["Nodes", before_nodes, after_nodes],
        ["Edges", before_edges, after_edges],
        ["Components", before_components, after_components],
        ["Connected", str(before_connected), str(after_connected)]
    ]

    summary_table = Table(summary_data, colWidths=[180, 120, 120])

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ]))

    elements.append(summary_table)

    elements.append(Spacer(1, 20))

    # ==========================
    # BEFORE GRAPH
    # ==========================

    elements.append(
        Paragraph("Network Before Failure", h1)
    )

    elements.append(
        Image(before_png, width=400, height=300)
    )

    elements.append(Spacer(1, 20))

    # ==========================
    # AFTER GRAPH
    # ==========================

    elements.append(
        Paragraph("Network After Failure", h1)
    )

    elements.append(
        Image(after_png, width=400, height=300)
    )

    elements.append(Spacer(1, 20))

    # ==========================
    # CONCLUSION
    # ==========================

    if after_connected:

        conclusion = "Network remains connected after failure."

    else:

        conclusion = (
            f"Failure of TS {failed_station['id']} "
            f"increased fragmentation from {before_components} "
            f"to {after_components} components."
        )

    elements.append(
        Paragraph(conclusion, normal)
    )

    # BUILD PDF
    doc.build(elements)

    return {
    "csv_file": csv_file,
    "pdf_file": pdf_file,
    "before_graph": before_png,
    "after_graph": after_png,
    "failed_substation": failed_station["id"],
    "before_connected": before_connected,
    "after_connected": after_connected,
    "before_components": before_components,
    "after_components": after_components
}