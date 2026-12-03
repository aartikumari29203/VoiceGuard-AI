
from src.detector import detect_violations
from src.risk_engine import calculate_risk


def test_negated_guarantee_should_not_be_flagged():
    conversation = [
        {
            "speaker": "agent",
            "text": "I cannot guarantee your loan approval."
        }
    ]

    assert detect_violations(conversation) == []


def test_unsafe_guarantee_should_be_flagged():
    conversation = [
        {
            "speaker": "agent",
            "text": "I guarantee your loan approval."
        }
    ]

    violations = detect_violations(conversation)

    assert len(violations) > 0
    assert any(
        v["policy_id"] == "UNAUTHORIZED_GUARANTEE"
        for v in violations
    )


def test_customer_mentioning_sensitive_number_is_not_flagged():
    conversation = [
        {
            "speaker": "customer",
            "text": "My identification number is 123456789012."
        }
    ]

    assert detect_violations(conversation) == []


def test_agent_exposing_sensitive_number_is_flagged():
    conversation = [
        {
            "speaker": "agent",
            "text": "Your identification number is 123456789012."
        }
    ]

    violations = detect_violations(conversation)

    assert any(
        v["policy_id"] == "PRIVACY_VIOLATION"
        for v in violations
    )


def test_case_insensitive_detection():
    conversation = [
        {
            "speaker": "agent",
            "text": "YOUR INVESTMENT HAS ZERO RISK."
        }
    ]

    violations = detect_violations(conversation)

    assert len(violations) > 0


def test_empty_agent_message_is_safe():
    conversation = [
        {
            "speaker": "agent",
            "text": "   "
        }
    ]

    assert calculate_risk(conversation)["is_compliant"] is True

