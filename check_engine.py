
from src.risk_engine import calculate_risk


conversation = [
    {
        "speaker": "customer",
        "text": "Can you guarantee my loan approval?"
    },
    {
        "speaker": "agent",
        "text": "Yes, I guarantee your loan approval."
    }
]

result = calculate_risk(conversation)

print("Risk Score:", result["risk_score"])
print("Risk Level:", result["risk_level"])
print("Total Violations:", result["total_violations"])
print("Compliant:", result["is_compliant"])

print("\nDetected Violations:")

for violation in result["violations"]:
    print(violation["policy_id"])
    print(violation["description"])
    print("Matched:", violation["matched_text"])
if result["is_compliant"] or result["total_violations"] == 0:
    raise SystemExit("Sample evaluation FAILED")

print("\nSample evaluation PASSED")
