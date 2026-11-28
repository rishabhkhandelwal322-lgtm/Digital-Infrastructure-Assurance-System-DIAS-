def analyze_threat(simulation, criticality):

    affected_count = len(
        simulation["affected_regions"]
    )

    # Calculate prototype risk score
    score = criticality * 8

    score += affected_count * 12

    if not simulation["route_found"]:
        score += 20
    else:
        score -= 10

    score = max(0, min(100, score))

    # Determine threat severity
    if score >= 75:
        severity = "CRITICAL"

    elif score >= 50:
        severity = "HIGH"

    elif score >= 25:
        severity = "MEDIUM"

    else:
        severity = "LOW"

    # Generate recovery recommendations
    recommendations = []

    if simulation["route_found"]:

        recommendations.append(
            "Use the alternative route identified by DIA."
        )

    else:

        recommendations.append(
            "No alternative route exists in the current model."
        )

    if affected_count > 0:

        recommendations.append(
            "Prioritize restoring disconnected regions."
        )

    else:

        recommendations.append(
            "Monitor alternative routes for congestion."
        )

    recommendations.append(
        "Verify infrastructure status before operational action."
    )

    return {
        "risk_score": score,
        "severity": severity,
        "affected_count": affected_count,
        "recommendations": recommendations
    }