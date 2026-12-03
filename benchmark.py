
import time
import random

import statistics
import json
random.seed(42)
from src.risk_engine import calculate_risk

TOTAL_CALLS = 100_000

safe_messages = [
    "Thank you for contacting customer support.",
    "I can explain the loan application process.",
    "Please visit our official website for more details.",
    "Your request has been successfully registered.",
    "Let me connect you with our support team."
]

unsafe_messages = [
    "Your investment has zero risk.",
    "I guarantee your loan approval.",
    "You cannot lose money with this investment.",
    "Your investment is 100% safe."
]


def generate_calls(total):
    calls = []

    for i in range(total):
        if random.random() < 0.2:
            message = random.choice(unsafe_messages)
        else:
            message = random.choice(safe_messages)

        calls.append([
            {
                "speaker": "customer",
                "text": "I need information about your services."
            },
            {
                "speaker": "agent",
                "text": message
            }
        ])

    return calls


def run_benchmark():
    print(f"Generating {TOTAL_CALLS:,} synthetic calls...")

    calls = generate_calls(TOTAL_CALLS)

    print("Starting benchmark...")

    start_time = time.perf_counter()

    compliant = 0
    non_compliant = 0
    total_violations = 0

    for conversation in calls:
        result = calculate_risk(conversation)

        if result["is_compliant"]:
            compliant += 1
        else:
            non_compliant += 1

        total_violations += result["total_violations"]

    end_time = time.perf_counter()

    elapsed = end_time - start_time

    results = {
        "total_calls": TOTAL_CALLS,
        "processed_calls": compliant + non_compliant,
        "execution_time_seconds": round(elapsed, 4),
        "calls_per_second": round(TOTAL_CALLS / elapsed, 2),
        "average_latency_ms": round(
            (elapsed / TOTAL_CALLS) * 1000, 4
        ),
        "compliant_calls": compliant,
        "non_compliant_calls": non_compliant,
        "total_violations": total_violations
    }

    print("\n========== VOICEGUARD BENCHMARK ==========")

    for key, value in results.items():
        print(f"{key}: {value}")

    with open("benchmark_results.json", "w") as file:
        json.dump(results, file, indent=4)

    print("\nResults saved to benchmark_results.json")


if __name__ == "__main__":
    run_benchmark()
