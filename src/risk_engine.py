from src.detector import detect_violations


def calculate_risk(conversation):
    violations = detect_violations(conversation)

    total_score = sum(v["weight"] for v in violations)
    risk_score = min(total_score, 100)

    if any(v["severity"] in ["CRITICAL", "HIGH"] for v in violations):
        risk_level = "HIGH"
    elif risk_score >= 20:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "total_violations": len(violations),
        "violations": violations,
        "is_compliant": len(violations) == 0
    }
