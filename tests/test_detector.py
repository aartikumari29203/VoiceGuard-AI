
import pytest

from src.detector import detect_violations
from src.risk_engine import calculate_risk


def test_unauthorized_guarantee():
    conversation = [
        {
            "speaker": "agent",
            "text": "I guarantee your loan approval."
        }
    ]

    result = detect_violations(conversation)

    assert len(result) > 0


def test_customer_statement_not_flagged():
    conversation = [
        {
            "speaker": "customer",
            "text": "I guarantee my loan approval."
        }
    ]

    result = detect_violations(conversation)

    assert len(result) == 0


def test_privacy_violation():
    conversation = [
        {
            "speaker": "agent",
            "text": "Your Aadhaar number is 123456789012."
        }
    ]

    result = detect_violations(conversation)

    assert any(
        v["policy_id"] == "PRIVACY_VIOLATION"
        for v in result
    )


def test_safe_conversation():
    conversation = [
        {
            "speaker": "agent",
            "text": "Your application is currently under review."
        }
    ]

    result = calculate_risk(conversation)

    assert result["risk_level"] == "LOW"
    assert result["is_compliant"] is True


def test_invalid_input():
    with pytest.raises(ValueError):
        detect_violations("invalid input")


def test_empty_conversation():
    result = calculate_risk([])

    assert result["risk_score"] == 0
    assert result["risk_level"] == "LOW"
    assert result["is_compliant"] is True
