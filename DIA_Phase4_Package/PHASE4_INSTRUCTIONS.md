# Digital Infrastructure Assurance (DIA) — Phase 4

This package adds the Phase 4 infrastructure dataset and NetworkX graph engine.

## Files

- `infrastructure.json` — illustrative network with 7 nodes and 8 cable links.
- `simulator.py` — loads and validates the dataset, builds the graph, and returns network information.

## Setup

Activate your existing virtual environment, then install NetworkX if needed:

```powershell
pip install networkx
```

Keep both files in the same directory as your existing `main.py`.

## Quick test

From the backend project directory:

```powershell
python -c "from simulator import get_network_metrics; print(get_network_metrics())"
```

Expected key values:

- `node_count`: 7
- `edge_count`: 8
- `is_connected`: True

## Connect to existing FastAPI endpoints

Do not create duplicate routes. In your existing `main.py`, add these imports:

```python
from simulator import get_infrastructure_data, get_network_status, get_network_metrics
```

In your existing `GET /api/dia/infrastructure` route, return:

```python
return get_infrastructure_data()
```

In your existing `GET /api/dia/status` route, return:

```python
return get_network_status()
```

Optionally add this new route:

```python
@app.get("/api/dia/network-metrics")
def dia_network_metrics():
    return get_network_metrics()
```

Keep your existing `/`, `/api/dia/health`, and `/api/dia/simulate` routes. Do not replace your whole `main.py` with snippets.

## Data note

The locations, links, capacities, latency values, and criticality scores are sample values for a hackathon prototype. They are not live measurements or verified real-world cable topology.
