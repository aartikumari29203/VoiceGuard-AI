Problem 4 – AI Voice Agent Safety & Invariant Verification

Candidate Name: Aarti Kumari

Institution & Roll Identifier: Vellore Institute of Technology, Vellore |   23BCE0382

GitHub Repository Link: https://github.com/aartikumari29203/VoiceGuard-AI

Target Commit Hash: cd250cc

1. Problem Definition

Autonomous voice agents can make unauthorized commitments, misleading financial claims, or expose sensitive information during customer interactions. At a scale of 100,000 daily calls, manually reviewing every conversation is impractical. VoiceGuard AI provides an automated prototype for identifying policy violations, assigning risk levels, and maintaining explainable audit records.

2. Solution Approach with Use Case

The system accepts a conversation containing speaker labels and message text.
1. Users can submit individual calls through the dashboard or API, and batch requests through the API.
2. The detection engine checks agent messages against predefined policy patterns.
3. Detected violations receive severity levels and weights.
4. The risk engine calculates a capped risk score and classifies the call.
5. Results are stored in SQLite and made available through the dashboard and reporting API.

Example: An agent saying "I guarantee your loan approval" triggers guarantee and unauthorized-commitment policies.

A deterministic rule-based design was selected for predictable execution, explainability, and low computational overhead. The trade-off is reduced semantic understanding compared with a trained language model.

3. User Interface Design

The Streamlit dashboard provides:
- Call analysis with risk scores and detected violations.
- Overview KPIs and compliance statistics.
- Risk distribution and violation-category charts.
- Searchable call reports.
- Synthetic benchmark performance metrics.

FastAPI provides interactive API documentation for integration and testing.

4. System Architecture & Technical Approach

   The modular Python architecture separates detection (detector.py), risk calculation (risk_engine.py), persistence (database.py), API services (api.py), and presentation (dashboard/app.py).

   For each conversation, policy patterns are evaluated against agent messages. Each detected violation contributes its assigned weight:

   Risk Score = min(Σ violation weights, 100)

   A HIGH or CRITICAL violation produces HIGH risk. Otherwise, scores of at least 20 produce MEDIUM risk; lower scores produce LOW risk.

   FastAPI handles individual and batch requests. SQLite stores call IDs, risk information, timestamps, and serialized analysis results. Streamlit presents audit information.

5. Invariants, Concurrency & Edge Conditions

The automated suite currently contains 19 passing tests.

Verified conditions include:
- Customer messages do not trigger agent violations.
- Safe conversations remain compliant.
- HIGH and CRITICAL violations produce HIGH risk.
- Risk scores remain between 0 and 100.
- Invalid input is rejected.
- Empty conversations are handled safely.
- Negated guarantees are not flagged by the implemented negation heuristic.
- Repeated call IDs do not create duplicate database records.

Adversarial tests cover capitalization, sensitive-number patterns, customer attribution, and negated statements.

The current implementation is a single-process prototype. Production concurrency, distributed ingestion, and multi-worker database consistency require additional engineering.

6. Empirical Benchmarks & Performance Metrics

A synthetic in-memory benchmark processed 100,000 generated conversations.

Metric

Observed result

Calls processed

100,000

Execution time

1.9057 seconds

Throughput

52,473.63 calls/second

Average latency

0.0191 ms

Compliant calls

79,955

Non-compliant calls

20,045

Violations detected

25,001

Environment: Windows, Python 3.12.10, local virtual environment.

Workload: Synthetic conversations evaluated by the in-memory detection and risk-calculation engine.

These results do not measure end-to-end API/database throughput or production accuracy. Precision, recall, and false-negative rates have not yet been established against a labelled dataset.

7. Trade-Off Analysis & Scalability Limits

Regular expressions offer predictable, inexpensive execution but cannot reliably interpret complex context, sarcasm, or indirect statements. The lightweight negation heuristic addresses a limited set of cases.

At 10× workload, likely bottlenecks include sequential processing, Python execution, SQLite writes, and rule evaluation. Proposed improvements include asynchronous ingestion, worker-based processing, batch optimization, indexed production storage, and semantic classification with human-reviewed policy datasets.

8. AI Assistance Audit Log

ChatGPT was used selectively for debugging assistance, code review suggestions, and test-case brainstorming. All implementation changes were reviewed, modified where necessary, and validated through local execution and automated tests.

During development, an initial risk-classification implementation incorrectly assigned MEDIUM risk to a violation explicitly marked HIGH severity. This was identified through testing and corrected by prioritizing violation severity over the numerical score threshold.

A keyword-based detection rule also incorrectly flagged a statement explicitly denying a guarantee. This limitation was identified through adversarial testing and addressed using a negation-handling heuristic. The corrected implementation was verified with automated tests.