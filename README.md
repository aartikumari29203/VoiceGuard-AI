VoiceGuard AI

AI Voice Agent Safety & Invariant Verification

VoiceGuard AI is a prototype safety-auditing framework designed to analyze autonomous voice-agent conversations, identify potential policy violations, assign risk scores, and store explainable audit reports.

It targets the Yubi Engineering Campus Challenge — Problem 4: AI Voice Agent Safety & Invariant Verification.

1. Features

Detects unauthorized financial guarantees.

Identifies potentially misleading financial claims.

Detects unauthorized financial commitments.

Flags potentially exposed sensitive identifiers.

Assigns risk scores and LOW, MEDIUM, or HIGH risk levels.

Provides explainable violations with matched text and message indices.

Supports individual and batch analysis through FastAPI.

Stores reports in SQLite.

Provides an interactive Streamlit dashboard.

Includes automated unit, invariant, and adversarial tests.

Includes a synthetic 100,000-call performance benchmark.

2. Architecture

VoiceGuard AI
│
├── dashboard/
│   └── app.py
│       Streamlit analytics and call analysis UI
│
├── src/
│   ├── detector.py
│   │   Policy pattern detection and negation handling
│   ├── risk_engine.py
│   │   Risk scoring and classification
│   ├── database.py
│   │   SQLite persistence and report retrieval
│   └── api.py
│       FastAPI endpoints
│
├── tests/
│   ├── test_detector.py
│   ├── test_invariants.py
│   └── test_adversarial.py
│
├── benchmark.py
├── benchmark_results.json
├── requirements.txt
├── Dockerfile
├── README.md
└── SUBMISSION.md

3. Technology Stack

Python 3.12.10

FastAPI and Uvicorn

Streamlit

SQLite

Pandas and Plotly

Pytest

4. Installation

Clone the repository:

git clone <https://github.com/aartikumari29203>
cd VoiceGuard-AI

Create a virtual environment:

python -m venv venv

Activate it on Windows PowerShell:

.\venv\Scripts\Activate.ps1

On macOS/Linux:

source venv/bin/activate

Install pinned dependencies:

pip install -r requirements.txt

5. Run the Application

Start the API in the first terminal:

python -m uvicorn src.api:app --host 127.0.0.1 --port 8000

Open interactive API documentation:

http://127.0.0.1:8000/docs

Start the dashboard in a second terminal:

streamlit run dashboard/app.py

Open:

http://localhost:8501

6. API Endpoints

Method

Endpoint

Purpose

GET

/health

API health check

POST

/analyze

Analyze one conversation

POST

/analyze/batch

Analyze multiple conversations

GET

/reports

Retrieve stored reports

Example request:

{
  "call_id": "CALL-001",
  "conversation": [
    {
      "speaker": "customer",
      "text": "Can I get a loan?"
    },
    {
      "speaker": "agent",
      "text": "I guarantee your loan approval."
    }
  ]
}

7. Run Tests

Run the complete automated test suite:

python -m pytest tests/ -v

The current suite contains 19 tests covering:

Policy detection

Safe and unsafe conversations

Customer-versus-agent attribution

Privacy-related patterns

Risk classification invariants

Negated statements

Adversarial inputs

Invalid and empty input

Latest verified result: 19 passed, 0 failed.

8. Performance Benchmark

Run:

python benchmark.py

The benchmark generates 100,000 synthetic conversations and records processing time, throughput, average latency, compliance counts, and detected violations.

Latest observed results:

Metric

Result

Calls processed

100,000

Execution time

2.6094 seconds

Throughput

38,323.01 calls/second

Average latency

0.0261 ms

Compliant calls

79,832

Non-compliant calls

20,168

Violations

25,288

These are in-memory detection-engine measurements on synthetic conversations. They do not represent end-to-end API, database, or production voice-processing throughput.

9. Limitations

Detection currently uses deterministic regular-expression policies and lightweight negation handling.

It does not perform full semantic or acoustic analysis.

Pattern matching can produce false positives and false negatives.

Sensitive-identifier patterns are illustrative and are not a complete PII detection system.

SQLite is suitable for this prototype but would require a scalable database and ingestion architecture for production workloads.

The benchmark uses synthetic data and does not establish real-world detection accuracy.

10. Reproducibility

Dependencies are pinned in requirements.txt. Test results, benchmark methodology, and the implementation limitations are documented in this repository.

For production-scale deployment, further work is needed on semantic detection, streaming ingestion, concurrency, monitoring, and database scaling.

License

Add the license selected for this repository before public release.