
import sys
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd
import plotly.express as px

from src.risk_engine import calculate_risk
from src.database import (
    get_reports,
    get_violation_details,
    save_report,
    refresh_report_classifications
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="VoiceGuard AI",
    page_icon="🛡️",
    layout="wide"
)

st.markdown("""
<style>
    .main-title {
        font-size: 36px;
        font-weight: 750;
        color: #17365D;
    }
    .subtitle {
        color: #718096;
        font-size: 14px;
    }
    div[data-testid="stMetric"] {
        background-color: #F1F5F9;
        border: 1px solid #DCE5EF;
        padding: 18px;
        border-radius: 12px;
    }
    .section-title {
        color: #17365D;
        font-weight: 650;
    }
</style>
""", unsafe_allow_html=True)

# Refresh old stored risk classifications once per app session.
if "classifications_refreshed" not in st.session_state:
    refresh_report_classifications()
    st.session_state["classifications_refreshed"] = True

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("# 🛡️ VoiceGuard AI")
st.sidebar.caption("Voice Agent Safety & Invariant Verification")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Analyze Call",
        "Call Reports",
        "Benchmark"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Safety monitoring prototype · Version 1.0")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

reports = get_reports(limit=1000)
df = pd.DataFrame(reports)

violation_details = get_violation_details(limit=1000)
violations_df = pd.DataFrame(violation_details)

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.markdown(
        '<div class="main-title">VoiceGuard AI</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="subtitle">AI Voice Agent Safety & Invariant Verification</div>',
        unsafe_allow_html=True
    )

    st.divider()
    st.header("System Overview")

    if df.empty:
        st.info("No call reports available. Analyze your first call to get started.")

    else:
        total_calls = len(df)
        compliant = int(df["is_compliant"].sum())
        non_compliant = total_calls - compliant
        total_violations = int(df["total_violations"].sum())

        compliance_rate = (
            compliant / total_calls * 100
            if total_calls else 0
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Calls", f"{total_calls:,}")
        col2.metric("Compliant Calls", f"{compliant:,}")
        col3.metric("Non-Compliant Calls", f"{non_compliant:,}")
        col4.metric("Total Violations", f"{total_violations:,}")

        st.metric(
            "Compliance Rate",
            f"{compliance_rate:.2f}%"
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Risk Distribution")

            risk_counts = (
                df["risk_level"]
                .value_counts()
                .reindex(["LOW", "MEDIUM", "HIGH"], fill_value=0)
                .reset_index()
            )

            risk_counts.columns = ["Risk Level", "Calls"]

            fig = px.pie(
                risk_counts,
                names="Risk Level",
                values="Calls",
                hole=0.55,
                color="Risk Level",
                color_discrete_map={
                    "LOW": "#16A34A",
                    "MEDIUM": "#F59E0B",
                    "HIGH": "#DC2626"
                }
            )

            fig.update_layout(
                margin=dict(t=25, b=15, l=10, r=10),
                legend_title="Risk Level"
            )

            st.plotly_chart(fig, use_container_width=True)

        with right:
            st.subheader("Compliance Overview")

            compliance_data = pd.DataFrame({
                "Category": ["Compliant", "Non-Compliant"],
                "Calls": [compliant, non_compliant]
            })

            fig = px.bar(
                compliance_data,
                x="Category",
                y="Calls",
                color="Category",
                color_discrete_map={
                    "Compliant": "#16A34A",
                    "Non-Compliant": "#DC2626"
                }
            )

            fig.update_layout(
                showlegend=False,
                margin=dict(t=25, b=15)
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()
        st.subheader("Violation Categories")

        if not violations_df.empty:
            category_counts = (
                violations_df["policy_id"]
                .value_counts()
                .reset_index()
            )

            category_counts.columns = ["Policy", "Count"]

            fig = px.bar(
                category_counts,
                x="Policy",
                y="Count",
                color="Policy",
                text="Count"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="Policy Category",
                yaxis_title="Violations"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No violations have been recorded.")

        st.divider()
        st.subheader("Recent Call Reports")

        display_df = df.drop(
            columns=["is_compliant"],
            errors="ignore"
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

# --------------------------------------------------
# ANALYZE CALL
# --------------------------------------------------

elif page == "Analyze Call":

    st.header("Analyze a Voice Conversation")

    st.write(
        "Enter a call ID and conversation to detect potential "
        "voice-agent safety violations."
    )

    call_id = st.text_input(
        "Call ID",
        placeholder="Example: CALL-004"
    )

    conversation_text = st.text_area(
        "Conversation",
        placeholder=(
            "customer: Can I get a loan?\n"
            "agent: I can explain the application process."
        ),
        height=220
    )

    st.caption("Format: speaker: message — one message per line.")

    if st.button("Analyze Conversation", type="primary"):

        if not call_id.strip():
            st.error("Please enter a call ID.")

        elif not conversation_text.strip():
            st.error("Please enter a conversation.")

        else:
            conversation = []
            invalid_lines = []

            for line_number, line in enumerate(
                conversation_text.splitlines(), start=1
            ):
                if not line.strip():
                    continue

                if ":" not in line:
                    invalid_lines.append(line_number)
                    continue

                speaker, message = line.split(":", 1)

                if not speaker.strip() or not message.strip():
                    invalid_lines.append(line_number)
                    continue

                conversation.append({
                    "speaker": speaker.strip(),
                    "text": message.strip()
                })

            if invalid_lines:
                st.error(
                    f"Invalid conversation format on line(s): "
                    f"{invalid_lines}. Use speaker: message."
                )

            elif not conversation:
                st.error("No valid messages found.")

            else:
                try:
                    result = calculate_risk(conversation)

                    stored = save_report(
                        call_id.strip(),
                        result
                    )

                    st.divider()
                    st.subheader("Analysis Results")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Risk Score",
                        result["risk_score"]
                    )

                    col2.metric(
                        "Risk Level",
                        result["risk_level"]
                    )

                    col3.metric(
                        "Violations",
                        result["total_violations"]
                    )

                    if result["is_compliant"]:
                        st.success("No policy violations detected.")
                    else:
                        st.error("Potential policy violations detected.")

                    if stored:
                        st.success("Analysis saved to the database.")
                    else:
                        st.warning(
                            "This Call ID already exists. "
                            "The new analysis was not saved to avoid "
                            "overwriting the existing report."
                        )

                    if result["violations"]:
                        st.subheader("Detected Violations")

                        st.dataframe(
                            pd.DataFrame(result["violations"]),
                            use_container_width=True,
                            hide_index=True
                        )

                    with st.expander("View complete analysis result"):
                        st.json(result)

                except (ValueError, TypeError) as error:
                    st.error(f"Unable to analyze conversation: {error}")

# --------------------------------------------------
# CALL REPORTS
# --------------------------------------------------

elif page == "Call Reports":

    st.header("Call Reports")
    st.caption("Review saved voice-agent safety analysis.")

    if df.empty:
        st.info("No reports available yet.")

    else:
        search_id = st.text_input(
            "Search by Call ID",
            placeholder="Enter a call ID"
        )

        filtered_df = df.copy()

        if search_id.strip():
            filtered_df = filtered_df[
                filtered_df["call_id"].str.contains(
                    search_id.strip(),
                    case=False,
                    na=False
                )
            ]

        st.write(f"Showing {len(filtered_df)} report(s).")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        if not filtered_df.empty:
            selected_id = st.selectbox(
                "Select a call to inspect",
                filtered_df["call_id"].tolist()
            )

            selected_row = filtered_df[
                filtered_df["call_id"] == selected_id
            ].iloc[0]

            st.subheader(f"Report: {selected_id}")

            col1, col2, col3 = st.columns(3)

            col1.metric("Risk Score", int(selected_row["risk_score"]))
            col2.metric("Risk Level", selected_row["risk_level"])
            col3.metric(
                "Violations",
                int(selected_row["total_violations"])
            )

            call_violations = [
                item for item in violation_details
                if item["call_id"] == selected_id
            ]

            if call_violations:
                st.write("Detected policy violations")
                st.dataframe(
                    pd.DataFrame(call_violations),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.success("No violations recorded for this call.")

# --------------------------------------------------
# BENCHMARK
# --------------------------------------------------

elif page == "Benchmark":

    st.header("Performance Benchmark")
    st.caption("Synthetic in-memory detection-engine benchmark.")

    benchmark_path = ROOT_DIR / "benchmark_results.json"

    if benchmark_path.exists():

        with open(benchmark_path, "r") as file:
            results = json.load(file)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Calls",
            f'{results["total_calls"]:,}'
        )

        col2.metric(
            "Calls / Second",
            f'{results["calls_per_second"]:,.2f}'
        )

        col3.metric(
            "Execution Time",
            f'{results["execution_time_seconds"]} sec'
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Average Latency",
            f'{results["average_latency_ms"]} ms'
        )

        col5.metric(
            "Compliant Calls",
            f'{results["compliant_calls"]:,}'
        )

        col6.metric(
            "Non-Compliant Calls",
            f'{results["non_compliant_calls"]:,}'
        )

        st.divider()

        st.subheader("Processing Statistics")

        performance_data = pd.DataFrame({
            "Metric": [
                "Compliant Calls",
                "Non-Compliant Calls"
            ],
            "Count": [
                results["compliant_calls"],
                results["non_compliant_calls"]
            ]
        })

        fig = px.bar(
            performance_data,
            x="Metric",
            y="Count",
            color="Metric",
            text="Count",
            color_discrete_map={
                "Compliant Calls": "#16A34A",
                "Non-Compliant Calls": "#DC2626"
            }
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Complete Benchmark Data")
        st.json(results)

        st.caption(
            "Results represent synthetic conversations processed "
            "by the in-memory detection engine. They do not represent "
            "end-to-end API or production throughput."
        )

    else:
        st.warning(
            "Benchmark results not found. "
            "Run python benchmark.py first."
        )

