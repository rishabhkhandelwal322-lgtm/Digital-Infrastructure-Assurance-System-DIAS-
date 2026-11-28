from simulator import (
    build_network_graph,
    get_infrastructure_data,
    get_network_metrics,
    get_network_status,
    get_cable_by_id,
)

data = get_infrastructure_data()
graph = build_network_graph()
metrics = get_network_metrics()
status = get_network_status()

assert len(data["nodes"]) == 7, "Expected 7 nodes"
assert len(data["cables"]) == 8, "Expected 8 cable records"
assert graph.number_of_nodes() == 7, "Graph should contain 7 nodes"
assert graph.number_of_edges() == 8, "Graph should contain 8 active links"
assert metrics["is_connected"] is True, "Prototype network should be connected"
assert get_cable_by_id("CABLE-01") is not None, "CABLE-01 should exist"
assert status["network_status"] == "operational"

print("DIA Phase 4 checks passed.")
print(metrics)
