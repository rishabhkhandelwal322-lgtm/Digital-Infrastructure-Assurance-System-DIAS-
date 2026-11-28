import json
import networkx as nx
from pathlib import Path

DATA_FILE = Path(__file__).parent / "infrastructure.json"


def load_network():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    graph = nx.Graph()

    graph.add_nodes_from(data["nodes"])

    for cable in data["cables"]:

        graph.add_edge(
            cable["source"],
            cable["target"],
            cable_id=cable["id"],
            weight=1 / cable["capacity"],
            capacity=cable["capacity"],
            criticality=cable["criticality"]
        )

    return graph, data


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

    source = failed_cable["source"]
    target = failed_cable["target"]

    # Simulate cable failure
    graph.remove_edge(source, target)

    # Search for an alternative route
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

    # Check regions reachable from India
    reachable = list(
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
        "affected_regions": affected
    }