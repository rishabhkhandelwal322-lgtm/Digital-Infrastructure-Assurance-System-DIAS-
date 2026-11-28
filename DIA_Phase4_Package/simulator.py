"""DIA Phase 4: infrastructure network graph engine.

All records in infrastructure.json are illustrative prototype data.
This module builds and queries the network; failure simulation is a later phase.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import networkx as nx

DATA_FILE = Path(__file__).resolve().parent / "infrastructure.json"


class InfrastructureDataError(ValueError):
    """Raised when the DIA infrastructure dataset is missing or invalid."""


def load_infrastructure_data() -> dict[str, Any]:
    """Load and validate the DIA infrastructure JSON file."""
    if not DATA_FILE.exists():
        raise InfrastructureDataError(
            f"Could not find {DATA_FILE.name}. Place it beside simulator.py."
        )

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise InfrastructureDataError(
            f"{DATA_FILE.name} contains invalid JSON: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise InfrastructureDataError("Infrastructure data must be a JSON object.")

    nodes = data.get("nodes")
    cables = data.get("cables")
    if not isinstance(nodes, list) or not isinstance(cables, list):
        raise InfrastructureDataError(
            "Dataset must contain 'nodes' and 'cables' arrays."
        )

    node_ids = set()
    for node in nodes:
        if not isinstance(node, dict) or not node.get("id") or not node.get("name"):
            raise InfrastructureDataError("Every node needs an id and a name.")
        if node["id"] in node_ids:
            raise InfrastructureDataError(f"Duplicate node ID: {node['id']}")
        node_ids.add(node["id"])

    cable_ids = set()
    for cable in cables:
        required = ("id", "source", "target", "capacity_gbps", "latency_ms", "status")
        if not isinstance(cable, dict) or any(key not in cable for key in required):
            raise InfrastructureDataError(
                f"Every cable must contain: {', '.join(required)}."
            )
        if cable["id"] in cable_ids:
            raise InfrastructureDataError(f"Duplicate cable ID: {cable['id']}")
        cable_ids.add(cable["id"])
        if cable["source"] not in node_ids or cable["target"] not in node_ids:
            raise InfrastructureDataError(
                f"{cable['id']} refers to a node that does not exist."
            )
        try:
            capacity = float(cable["capacity_gbps"])
            latency = float(cable["latency_ms"])
        except (TypeError, ValueError) as exc:
            raise InfrastructureDataError(
                f"{cable['id']} has invalid capacity or latency."
            ) from exc
        if capacity <= 0 or latency < 0:
            raise InfrastructureDataError(
                f"{cable['id']} must have positive capacity and non-negative latency."
            )

    return data


def build_network_graph(include_inactive: bool = False) -> nx.Graph:
    """Build an undirected graph; active links are included by default.

    Route weight is 1 / capacity_gbps, so higher-capacity links have
    a lower routing cost. This is a simple prototype metric, not real
    internet routing or a latency-optimal model.
    """
    data = load_infrastructure_data()
    graph = nx.Graph(project="Digital Infrastructure Assurance")

    for node in data["nodes"]:
        graph.add_node(node["id"], **node)

    for cable in data["cables"]:
        if not include_inactive and str(cable["status"]).lower() != "active":
            continue

        capacity = float(cable["capacity_gbps"])
        graph.add_edge(
            cable["source"],
            cable["target"],
            cable_id=cable["id"],
            name=cable.get("name", cable["id"]),
            capacity_gbps=capacity,
            latency_ms=float(cable["latency_ms"]),
            criticality=int(cable.get("criticality", 1)),
            status=str(cable["status"]).lower(),
            cable_type=cable.get("cable_type", "unknown"),
            weight=1.0 / capacity,
        )

    return graph


def get_infrastructure_data() -> dict[str, Any]:
    """Return the complete dataset for the DIA frontend."""
    return load_infrastructure_data()


def get_network_status() -> dict[str, Any]:
    """Return a compact status summary for the dashboard."""
    graph = build_network_graph()
    components = list(nx.connected_components(graph))
    node_count = graph.number_of_nodes()
    edge_count = graph.number_of_edges()

    return {
        "project": "Digital Infrastructure Assurance (DIA)",
        "network_status": "operational" if len(components) <= 1 else "degraded",
        "total_nodes": node_count,
        "active_connections": edge_count,
        "connected_components": len(components),
        "network_connected": nx.is_connected(graph) if node_count > 0 else False,
        "nodes": [
            {
                "id": node_id,
                "name": attrs.get("name", node_id),
                "region": attrs.get("region", "Unknown"),
                "criticality": attrs.get("criticality", 1),
            }
            for node_id, attrs in graph.nodes(data=True)
        ],
    }


def get_cable_by_id(cable_id: str) -> dict[str, Any] | None:
    """Find a cable record by its exact ID."""
    data = load_infrastructure_data()
    return next(
        (cable for cable in data["cables"] if cable["id"] == cable_id),
        None,
    )


def get_network_metrics() -> dict[str, Any]:
    """Return basic graph metrics useful for Phase 4 verification."""
    graph = build_network_graph()
    return {
        "node_count": graph.number_of_nodes(),
        "edge_count": graph.number_of_edges(),
        "is_connected": nx.is_connected(graph) if graph.number_of_nodes() else False,
        "average_degree": (
            round(sum(dict(graph.degree()).values()) / graph.number_of_nodes(), 2)
            if graph.number_of_nodes()
            else 0
        ),
        "nodes": list(graph.nodes),
        "cables": [
            attrs["cable_id"]
            for _, _, attrs in graph.edges(data=True)
        ],
    }
