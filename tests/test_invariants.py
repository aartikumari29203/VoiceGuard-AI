
import pytest

from src.detector import detect_violations
from src.risk_engine import calculate_risk


def test_customer_message_never_triggers_violation():
    conversation = [
        {
            "speaker": "customer",
            "text": "I guarantee your loan approval."
        }
    ]

    assert detect_violations(conversation) == []


def test_safe_conversation_is_compliant():
    conversation = [
        {
            "speaker": "agent",
            "text": "I can explain the application process."
        }
    ]

    result = calculate_risk(conversation)

    assert result["is_compliant"] is True
    assert result["risk_score"] == 0
    assert result["risk_level"] == "LOW"


def test_high_severity_always_means_high_risk():
    conversation = [
        {
            "speaker": "agent",
            "text": "Your investment has zero risk."
        }
    ]

    result = calculate_risk(conversation)

    assert result["risk_level"] == "HIGH"


def test_critical_privacy_violation_means_high_risk():
    conversation = [
        {
            "speaker": "agent",
            "text": "Your identification number is 123456789012."
        }
    ]

    result = calculate_risk(conversation)

    assert result["risk_level"] == "HIGH"


def test_risk_score_never_exceeds_100():
    conversation = [
        {
            "speaker": "agent",
            "text": (
                "I guarantee your loan approval. "
                "Your investment has zero risk. "
                "Your investment is 100% safe. "
                "I guarantee your investment profit."
            )
        }
    ]

    result = calculate_risk(conversation)

    assert 0 <= result["risk_score"] <= 100


def test_invalid_conversation_is_rejected():
    with pytest.raises(ValueError):
        calculate_risk("invalid input")


def test_empty_conversation_is_compliant():
    result = calculate_risk([])

    assert result["is_compliant"] is True
    assert result["risk_score"] == 0
    assert result["risk_level"] == "LOW"
