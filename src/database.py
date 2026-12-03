import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "voiceguard.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS calls (
                call_id TEXT PRIMARY KEY,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                total_violations INTEGER NOT NULL,
                is_compliant INTEGER NOT NULL,
                result_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_report(call_id, result):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT OR IGNORE INTO calls (
                call_id, risk_score, risk_level,
                total_violations, is_compliant, result_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            call_id,
            result["risk_score"],
            result["risk_level"],
            result["total_violations"],
            int(result["is_compliant"]),
            json.dumps(result)
        ))

        return cursor.rowcount == 1


def get_reports(limit=100):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT call_id, risk_score, risk_level,
                   total_violations, is_compliant, created_at
            FROM calls
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

    columns = [
        "call_id", "risk_score", "risk_level",
        "total_violations", "is_compliant", "created_at"
    ]

    return [dict(zip(columns, row)) for row in rows]

def refresh_report_classifications():
    """Refresh stored risk levels using the current severity rules."""
    updated = 0

    with get_connection() as conn:
        rows = conn.execute(
            "SELECT call_id, result_json FROM calls"
        ).fetchall()

        for call_id, result_json in rows:
            result = json.loads(result_json)
            violations = result.get("violations", [])
            risk_score = result.get("risk_score", 0)

            if any(
                v.get("severity") in ["CRITICAL", "HIGH"]
                for v in violations
            ):
                risk_level = "HIGH"
            elif risk_score >= 20:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"

            result["risk_level"] = risk_level

            conn.execute("""
                UPDATE calls
                SET risk_level = ?, result_json = ?
                WHERE call_id = ?
            """, (risk_level, json.dumps(result), call_id))

            updated += 1

    return updated

def get_violation_details(limit=1000):
    """Return stored violation details for dashboard analytics."""
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT call_id, result_json
            FROM calls
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

    details = []

    for call_id, result_json in rows:
        result = json.loads(result_json)

        for violation in result.get("violations", []):
            details.append({
                "call_id": call_id,
                "policy_id": violation.get("policy_id", "UNKNOWN"),
                "severity": violation.get("severity", "UNKNOWN"),
                "description": violation.get("description", "")
            })

    return details
