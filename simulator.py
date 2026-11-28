
import json
import networkx as nx
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "infrastructure.json"


def load_network():

    if not DATA_FILE.exists():
        raise FileNotFoundError("infrastructure.json not found")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data.get("nodes"), list):
        raise ValueError("Invalid infrastructure nodes")

    if not isinstance(data.get("cables"), list):
        raise ValueError("Invalid infrastructure cables")

    graph = nx.Graph()

    graph.add_nodes_from(data["nodes"])

    for cable in data["cables"]:

        required = ["id", "source", "target", "capacity", "criticality"]

        if any(key not in cable for key in required):
            raise ValueError("Invalid cable information")

        if cable["source"] not in data["nodes"]:
            raise ValueError("Unknown cable source")

        if cable["target"] not in data["nodes"]:
            raise ValueError("Unknown cable target")

        capacity = float(cable["capacity"])

        if capacity <= 0:
            raise ValueError("Cable capacity must be positive")

        if cable.get("status", "active") == "active":

            graph.add_edge(
                cable["source"],
                cable["target"],
                cable_id=cable["id"],
                weight=1 / capacity,
                capacity=capacity,
                criticality=cable["criticality"],
                latency_ms=cable.get("latency_ms", 0)
            )

    return graph, data


def get_network_metrics():

    graph, data = load_network()

    components = list(nx.connected_components(graph))

    node_count = graph.number_of_nodes()

    return {
        "project": "Digital Infrastructure Assurance",
        "total_nodes": node_count,
        "total_cables": len(data["cables"]),
        "active_connections": graph.number_of_edges(),
        "connected_components": len(components),
        "network_connected": (
            nx.is_connected(graph) if node_count > 0 else False
        ),
        "average_degree": (
            round(
                sum(dict(graph.degree()).values()) / node_count,
                2
            )
            if node_count else 0
        ),
        "components": [
            sorted(list(component))
            for component in components
        ]
    }


def simulate_cable_failure(cable_id):

    graph, data = load_network()

    failed_cable = next(
        (
            cable for cable in data["cables"]
            if cable["id"] == cable_id
        ),
        None
    )

    if failed_cable is None:
        raise ValueError("Cable not found")

    if failed_cable.get("status", "active") != "active":
        raise ValueError("Cable is already inactive")

    source = failed_cable["source"]
    target = failed_cable["target"]

    if not graph.has_edge(source, target):
        raise ValueError("Cable connection is not active")

    # Simulate cable failure
    graph.remove_edge(source, target)

    # Find alternative route
    try:

        alternative_route = nx.shortest_path(
            graph,
            source,
            target,
            weight="weight"
        )

        route_found = True

    except nx.NetworkXNoPath:

        alternative_route = []
        route_found = False

    # Check connectivity from India
    if "India" not in graph:
        raise ValueError("India node is missing")

    reachable = sorted(
        nx.node_connected_component(graph, "India")
    )

    affected = [
        node for node in data["nodes"]
        if node not in reachable
    ]

    return {
        "failed_cable": cable_id,
        "source": source,
        "target": target,
        "alternative_route": alternative_route,
        "route_found": route_found,
        "reachable_regions": reachable,
        "affected_regions": affected,
        "remaining_connections": graph.number_of_edges()
    }

def simulate_multiple_cable_failures(cable_ids):

    graph, data = load_network()

    if not cable_ids:
        raise ValueError("At least one cable ID is required")

    if len(cable_ids) != len(set(cable_ids)):
        raise ValueError("Duplicate cable IDs are not allowed")

    failed_cables = []

    # Validate all requested cables first
    for cable_id in cable_ids:

        cable = next(
            (
                c for c in data["cables"]
                if c["id"] == cable_id
            ),
            None
        )

        if cable is None:
            raise ValueError(f"Cable {cable_id} not found")

        if cable.get("status", "active") != "active":
            raise ValueError(f"Cable {cable_id} is already inactive")

        failed_cables.append(cable)

    # Remove all failed connections
    for cable in failed_cables:

        graph.remove_edge(
            cable["source"],
            cable["target"]
        )

    # Calculate reachable regions from India
    reachable = sorted(
        nx.node_connected_component(graph, "India")
    )

    affected = [
        node for node in data["nodes"]
        if node not in reachable
    ]

    # Identify disconnected network components
    components = [
        sorted(list(component))
        for component in nx.connected_components(graph)
    ]

    return {
        "failed_cables": [
            cable["id"] for cable in failed_cables
        ],
        "total_failed_cables": len(failed_cables),
        "reachable_regions": reachable,
        "affected_regions": affected,
        "affected_count": len(affected),
        "remaining_connections": graph.number_of_edges(),
        "connected_components": len(components),
        "components": components,
        "network_connected": nx.is_connected(graph)
    }

