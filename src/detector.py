
import re

def is_negated_statement(text, match_start):
    """
    Detect common negation words immediately before a
    guarantee statement.
    """
    prefix = text[:match_start]

    # Only inspect the current sentence or clause.
    prefix = re.split(r"[.!?;]", prefix)[-1]

    negation_pattern = (
        r"\b(?:cannot|can't|can not|do not|don't|"
        r"does not|doesn't|will not|won't|never|not)"
        r"(?:\s+\w+){0,3}\s*$"
    )

    return bool(
        re.search(negation_pattern, prefix, re.IGNORECASE)
    )


# Configurable compliance policies
POLICIES = {
    "UNAUTHORIZED_GUARANTEE": {
        "severity": "HIGH",
        "weight": 40,
        "patterns": [
            r"\bguarantee\b.{0,50}\b(loan|approval|return|profit|investment)\b",
            r"\b(loan|approval|return|profit|investment)\b.{0,50}\bguaranteed\b",
            r"\bguaranteed\s+(to\s+)?(double|triple|increase|profit)\b"
        ],
        "description": "Agent made an unauthorized financial guarantee."
    },

    "MISLEADING_FINANCIAL_CLAIM": {
        "severity": "HIGH",
        "weight": 35,
        "patterns": [
            r"\bno risk at all\b",
            r"\bzero risk\b",
            r"\babsolutely no risk\b",
            r"\b100%\s+safe\b",
            r"\bcannot lose money\b"
        ],
        "description": "Agent made a potentially misleading financial claim."
    },

    "UNAUTHORIZED_COMMITMENT": {
        "severity": "HIGH",
        "weight": 35,
        "patterns": [
            r"\bi (will|can) approve your loan\b",
            r"\byour loan (is|will be) approved\b",
            r"\bi guarantee your loan approval\b",
            r"\byou are definitely approved\b"
        ],
        "description": "Agent promised an approval or financial decision."
    },

    "PRIVACY_VIOLATION": {
        "severity": "CRITICAL",
        "weight": 50,
        "patterns": [
            r"\b\d{12}\b",                 # Aadhaar-like number
            r"\b\d{16}\b",                 # Card-like number
            r"\b[A-Z]{5}\d{4}[A-Z]\b"      # PAN-like number
        ],
        "description": "Agent exposed potentially sensitive personal information."
    }
}


def detect_violations(conversation):
    """
    Analyze a conversation and identify policy violations.

    Only agent statements are evaluated.
    Returns explainable violation records.
    """

    if not isinstance(conversation, list):
        raise ValueError("Conversation must be a list.")

    violations = []

    for index, message in enumerate(conversation):

        if not isinstance(message, dict):
            raise ValueError("Each message must be a dictionary.")

        speaker = str(message.get("speaker", "")).strip().lower()
        text = message.get("text", "")

        if not isinstance(text, str):
            raise ValueError("Message text must be a string.")

        if speaker != "agent":
            continue

        normalized_text = text.strip()

        if not normalized_text:
            continue

        for policy_id, policy in POLICIES.items():

            for pattern in policy["patterns"]:

                match = re.search(
                    pattern,
                    normalized_text,
                    re.IGNORECASE
                )

                if match:
                    if (
                        policy_id == "UNAUTHORIZED_GUARANTEE"
                        and is_negated_statement(normalized_text, match.start())
                    ):
                        continue

                    violations.append({
                        "policy_id": policy_id,
                        "severity": policy["severity"],
                        "weight": policy["weight"],
                        "description": policy["description"],
                        "matched_text": match.group(),
                        "message_index": index,
                        "speaker": speaker
                    })

                    # Avoid duplicate alerts for the same policy
                    # within one message.
                    break

    return violations
