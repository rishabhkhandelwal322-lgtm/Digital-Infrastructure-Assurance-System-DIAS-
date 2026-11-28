from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from simulator import (
    load_network,
    simulate_cable_failure
)

from analyzer import analyze_threat


app = FastAPI(
    title="Digital Infrastructure Assurance (DIA)",
    description=(
        "Global Internet Resilience "
        "Intelligence and Simulation System"
    ),
    version="1.0.0",
    docs_url="/api/dia/docs"
)


# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


class SimulationRequest(BaseModel):
    cable_id: str


# Homepage
@app.get("/")
def home():

    return {
        "project": "Digital Infrastructure Assurance",
        "abbreviation": "DIA",
        "status": "online",
        "message": "DIA Backend Engine is running"
    }


# Backend health
@app.get("/api/dia/health")
def health():

    return {
        "project": "Digital Infrastructure Assurance",
        "status": "healthy"
    }


# Infrastructure information
@app.get("/api/dia/infrastructure")
def infrastructure():

    graph, data = load_network()

    return data


# Network status
@app.get("/api/dia/status")
def status():

    graph, data = load_network()

    return {
        "project": "Digital Infrastructure Assurance",
        "network": "Sample infrastructure",
        "nodes": graph.number_of_nodes(),
        "connections": graph.number_of_edges(),
        "status": "operational"
    }


# Cable failure simulation
@app.post("/api/dia/simulate")
def simulate(request: SimulationRequest):

    try:

        result = simulate_cable_failure(
            request.cable_id
        )

        _, data = load_network()

        cable = next(
            c for c in data["cables"]
            if c["id"] == request.cable_id
        )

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
        )