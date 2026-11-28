
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from simulator import (
    load_network,
    simulate_cable_failure,
    simulate_multiple_cable_failures,
    get_network_metrics
)

from analyzer import analyze_threat


# ==========================================
# DIGITAL INFRASTRUCTURE ASSURANCE (DIA)
# ==========================================

app = FastAPI(
    title="Digital Infrastructure Assurance (DIA)",
    description=(
        "Global Internet Resilience "
        "Intelligence and Simulation System"
    ),
    version="1.1.0",
    docs_url="/api/dia/docs"
)


# ==========================================
# FRONTEND CONNECTION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# REQUEST MODEL
# ==========================================

class SimulationRequest(BaseModel):

    cable_id: str = Field(
        min_length=1,
        description="Cable ID, for example CABLE-01"
    )

class MultipleSimulationRequest(BaseModel):

    cable_ids: list[str] = Field(
        min_length=1,
        description="List of cable IDs to fail simultaneously"
    )


# ==========================================
# HOMEPAGE
# ==========================================

@app.get("/")
def home():

    return {
        "project": "Digital Infrastructure Assurance",
        "abbreviation": "DIA",
        "status": "online",
        "message": "DIA Backend Engine is running"
    }


# ==========================================
# BACKEND HEALTH
# ==========================================

@app.get("/api/dia/health")
def health():

    return {
        "project": "Digital Infrastructure Assurance",
        "abbreviation": "DIA",
        "status": "healthy"
    }


# ==========================================
# INFRASTRUCTURE INFORMATION
# ==========================================

@app.get("/api/dia/infrastructure")
def infrastructure():

    try:

        graph, data = load_network()

        return data

    except (ValueError, FileNotFoundError) as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error


# ==========================================
# NETWORK STATUS
# ==========================================

@app.get("/api/dia/status")
def status():

    try:

        graph, data = load_network()

        return {
            "project": "Digital Infrastructure Assurance",
            "network": "Sample infrastructure",
            "nodes": graph.number_of_nodes(),
            "connections": graph.number_of_edges(),
            "status": (
                "operational"
                if graph.number_of_nodes() > 0
                and __import__("networkx").is_connected(graph)
                else "degraded"
            )
        }

    except (ValueError, FileNotFoundError) as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error


# ==========================================
# NETWORK METRICS
# ==========================================

@app.get("/api/dia/network-metrics")
def network_metrics():

    try:

        return get_network_metrics()

    except (ValueError, FileNotFoundError) as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error


# ==========================================
# CABLE FAILURE SIMULATION
# ==========================================

@app.post("/api/dia/simulate")
def simulate(request: SimulationRequest):

    try:

        # Run infrastructure failure simulation
        result = simulate_cable_failure(
            request.cable_id
        )

        # Load cable information
        _, data = load_network()

        cable = next(
            (
                c for c in data["cables"]
                if c["id"] == request.cable_id
            ),
            None
        )

        if cable is None:

            raise ValueError("Cable not found")

        # Analyze infrastructure threat
        analysis = analyze_threat(
            result,
            cable["criticality"]
        )

        return {
            "project": "Digital Infrastructure Assurance",
            "abbreviation": "DIA",
            "simulation": result,
            "analysis": analysis
        }

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except (FileNotFoundError, KeyError) as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error

# ==========================================
# MULTIPLE CABLE FAILURE SIMULATION
# ==========================================

@app.post("/api/dia/simulate-multiple")
def simulate_multiple(request: MultipleSimulationRequest):

    try:

        result = simulate_multiple_cable_failures(
            request.cable_ids
        )

        return {
            "project": "Digital Infrastructure Assurance",
            "abbreviation": "DIA",
            "simulation_type": "multiple_cable_failure",
            "simulation": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error



# ==========================================
# END OF DIA BACKEND APPLICATION
# ==========================================
