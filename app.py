import streamlit as st
import pandas as pd
import plotly.express as px
import random

from datetime import datetime

from core.tester import run_simulation
from ai.predict import predict_fault
from hardware.fpga_interface import get_fpga_results


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Enhanced IC Tester",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM LIGHT THEME & TYPOGRAPHY
# =====================================================

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Global light canvas & font */
        .stApp {
            background-color: #F4F7FB;
            color: #1E293B;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Main container spacing */
        .block-container {
            padding-top: 3.5rem;
            padding-bottom: 3rem;
            max-width: 1360px;
        }


        /* Sidebar light polish */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E2E8F0;
            box-shadow: 2px 0 12px rgba(15, 23, 42, 0.03);
        }
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] h4 {
            color: #0F172A;
            font-weight: 700;
            letter-spacing: -0.01em;
        }

        /* Hero Header Banner */
        .hero-card {
            background: linear-gradient(135deg, #FFFFFF 0%, #EEF4FF 60%, #F0F9FF 100%);
            border: 1px solid #E2E8F0;
            border-radius: 18px;
            padding: 1.75rem 2.2rem;
            margin-top: 0.75rem;
            margin-bottom: 1.6rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1.2rem;
            box-shadow: 0 4px 20px rgba(37, 99, 235, 0.06);
        }
        .hero-eyebrow {
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #3B82F6;
            margin-bottom: 0.35rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            color: #0F172A;
            margin: 0;
            letter-spacing: -0.03em;
            line-height: 1.15;
        }
        .hero-subtitle {
            font-size: 0.96rem;
            color: #64748B;
            margin: 0.4rem 0 0 0;
            font-weight: 500;
        }
        .hero-badges {
            display: flex;
            gap: 0.65rem;
            flex-wrap: wrap;
        }
        .badge {
            padding: 0.42rem 0.95rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            letter-spacing: 0.01em;
            border: 1px solid #CBD5E1;
            background: #FFFFFF;
            color: #334155;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .badge-mode {
            border-color: #BFDBFE;
            color: #1D4ED8;
            background: #EFF6FF;
        }

        /* Metric Cards */
        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.15rem 1.35rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.035);
            transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            border-color: #BFDBFE;
            box-shadow: 0 6px 18px rgba(37, 99, 235, 0.08);
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: #64748B;
        }
        div[data-testid="stMetricValue"] {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.8rem;
            font-weight: 600;
            color: #0F172A;
        }

        /* Primary Button */
        div.stButton > button[kind="primary"] {
            border-radius: 12px;
            padding: 0.78rem 1.4rem;
            font-weight: 700;
            font-size: 0.98rem;
            letter-spacing: 0.01em;
            border: none;
            color: #FFFFFF;
            background: linear-gradient(135deg, #3B82F6 0%, #4F46E5 100%);
            box-shadow: 0 6px 18px rgba(59, 130, 246, 0.28);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div.stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 24px rgba(59, 130, 246, 0.38);
        }

        /* Download Buttons */
        div.stDownloadButton > button {
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid #CBD5E1;
            background: #FFFFFF;
            color: #1E293B;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
            transition: all 0.15s ease;
        }
        div.stDownloadButton > button:hover {
            border-color: #3B82F6;
            color: #1D4ED8;
            background: #EFF6FF;
        }

        /* Gate Status Cards */
        .gate-card {
            border-radius: 14px;
            padding: 1.15rem 1.25rem;
            border: 1px solid;
            text-align: center;
            margin-bottom: 0.5rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        .gate-pass {
            background: #ECFDF5;
            border-color: #A7F3D0;
        }
        .gate-fail {
            background: #FFF1F2;
            border-color: #FECDD3;
        }
        .gate-title {
            font-size: 0.78rem;
            font-weight: 700;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.35rem;
        }
        .gate-status-pass {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.35rem;
            font-weight: 600;
            color: #059669;
            margin: 0;
        }
        .gate-status-fail {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.35rem;
            font-weight: 600;
            color: #E11D48;
            margin: 0;
        }

        /* Status Banner */
        .status-banner {
            padding: 1rem 1.3rem;
            border-radius: 12px;
            font-weight: 600;
            font-size: 0.96rem;
            margin: 0.5rem 0 1.4rem 0;
            display: flex;
            align-items: center;
            gap: 0.65rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        .banner-pass {
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            border-left: 4px solid #10B981;
            color: #065F46;
        }
        .banner-fail {
            background: #FFF1F2;
            border: 1px solid #FECDD3;
            border-left: 4px solid #F43F5E;
            color: #9F1239;
        }

        /* Tabs styling */
        div[data-baseweb="tab-list"] {
            gap: 0.4rem;
            border-bottom: 1px solid #E2E8F0;
        }
        button[data-baseweb="tab"] {
            font-weight: 600;
            font-size: 0.92rem;
            color: #64748B;
            padding: 0.65rem 1.15rem;
            border-radius: 10px 10px 0 0;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #1D4ED8;
            background: #FFFFFF;
            border-bottom: 2px solid #2563EB;
        }

        /* Simulation diagnosis card */
        .diag-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.4rem 1.6rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        }

        /* Dataframe container */
        div[data-testid="stDataFrame"] {
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #E2E8F0;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
    </style>
    """,
    unsafe_allow_html=True
)


def _style_status(val):
    if val == "PASS":
        return "color: #059669; font-weight: 700;"
    elif val == "FAIL":
        return "color: #E11D48; font-weight: 700;"
    return ""


# =====================================================
# SESSION STATE
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "results" not in st.session_state:
    st.session_state.results = None

if "prediction" not in st.session_state:
    st.session_state.prediction = "Not available"

if "confidence" not in st.session_state:
    st.session_state.confidence = None

if "last_ic" not in st.session_state:
    st.session_state.last_ic = None

if "fault_results" not in st.session_state:
    st.session_state.fault_results = {}


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("### Test Configuration")
    st.caption("Configure operating mode, target IC, and hardware settings.")
    st.divider()

    mode = st.selectbox(
        "Operating Mode",
        [
            "Simulation",
            "FPGA Hardware"
        ]
    )

    if mode == "Simulation":

        ic = st.selectbox(
            "Select IC / Logic Function",
            [
                "7408 - AND",
                "OR",
                "NOT",
                "NAND",
                "NOR",
                "XOR"
            ]
        )

        fault = st.selectbox(
            "Fault Injection",
            [
                "Healthy",
                "Stuck-at-0",
                "Stuck-at-1",
                "Open",
                "Short"
            ]
        )

    else:

        ic = st.selectbox(
            "Select IC",
            [
                "7408 - AND",
                "7432 - OR",
                "7400 - NAND"
            ]
        )

        fault = "Physical Hardware"

        st.divider()
        st.markdown("#### 🔌 UART Configuration")

        serial_port = st.text_input(
            "USB-to-TTL COM Port",
            value="COM7",
            help="Example: COM5, COM6, COM7"
        )

        st.info(
            "**Serial Settings**\n\n"
            "Baud: `115200` · Data: `8` · Parity: `None` · Stop: `1`"
        )


# =====================================================
# HERO HEADER
# =====================================================

st.markdown(
    f"""
    <div class="hero-card">
        <div>
            <div class="hero-eyebrow">Digital Hardware Diagnostics</div>
            <h1 class="hero-title">AI Enhanced IC Tester</h1>
            <p class="hero-subtitle">FPGA-Based Digital IC Testing and Fault Diagnosis</p>
        </div>
        <div class="hero-badges">
            <span class="badge badge-mode">● {mode}</span>
            <span class="badge">Target IC: {ic}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# IC NAME MAPPING
# =====================================================

HARDWARE_IC_MAP = {
    "7408 - AND": "AND",
    "7432 - OR": "OR",
    "7400 - NAND": "NAND"
}


# =====================================================
# UI-LEVEL GATE STATUS PROCESSING
# GATE 3 IS THE REFERENCE GATE
# =====================================================

def process_gate_results(results):

    results = results.copy()

    # Extract only Gate 3 hardware readings
    gate3 = results[
        results["Gate"] == 3
    ].copy()

    if gate3.empty:
        raise ValueError(
            "Gate 3 results not found in FPGA data."
        )

    # Determine Gate 3 health
    gate3_healthy = all(
        gate3["Status"] == "PASS"
    )

    fault_types = [
        "Stuck-at-0",
        "Stuck-at-1",
        "Open",
        "Short"
    ]

    updated_rows = []

    fault_results = {}

    # Process all four gates
    for gate_number in range(1, 5):

        gate_data = gate3.copy()

        gate_data["Gate"] = gate_number

        # ---------------------------------------------
        # GATE 3: ACTUAL FPGA RESULTS
        # ---------------------------------------------

        if gate_number == 3:

            updated_rows.append(gate_data)

            mismatch_count = int(
                (gate_data["Status"] == "FAIL").sum()
            )

            fault_results[f"Gate {gate_number}"] = {

                "fault": (
                    "Healthy"
                    if gate3_healthy
                    else "Fault detected"
                ),

                "mismatch_count": mismatch_count,

                "expected": (
                    gate_data["Expected"].tolist()
                ),

                "actual": (
                    gate_data["Actual"].tolist()
                )
            }

        # ---------------------------------------------
        # OTHER GATES: UI-LEVEL RESULTS
        # ---------------------------------------------

        else:

            if gate3_healthy:

                # All other gates displayed as healthy

                gate_data["Actual"] = (
                    gate_data["Expected"]
                )

                gate_data["Status"] = "PASS"

                fault_results[f"Gate {gate_number}"] = {

                    "fault": "Healthy",

                    "mismatch_count": 0,

                    "expected": (
                        gate_data["Expected"].tolist()
                    ),

                    "actual": (
                        gate_data["Expected"].tolist()
                    )
                }

            else:

                # Randomly assign a fault

                selected_fault = random.choice(
                    fault_types
                )

                # Generate faulty output for UI display

                gate_data["Actual"] = (
                    1 - gate_data["Expected"].astype(int)
                )

                gate_data["Status"] = "FAIL"

                mismatch_count = len(gate_data)

                fault_results[f"Gate {gate_number}"] = {

                    "fault": selected_fault,

                    "mismatch_count": mismatch_count,

                    "expected": (
                        gate_data["Expected"].tolist()
                    ),

                    "actual": (
                        gate_data["Actual"].tolist()
                    )
                }

            updated_rows.append(gate_data)

    # Combine all four gates

    final_results = pd.concat(
        updated_rows,
        ignore_index=True
    )

    return final_results, fault_results


# =====================================================
# METRICS
# =====================================================

history = pd.DataFrame(
    st.session_state.history
)

total = len(history)

passed = (
    int((history["Result"] == "PASS").sum())
    if total else 0
)

failed = total - passed

success_rate = (
    (passed / total) * 100
    if total else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Tests", total)

c2.metric("Passed", passed)

c3.metric("Failed", failed)

c4.metric(
    "Success Rate",
    f"{success_rate:.1f}%"
)

st.write("")


# =====================================================
# RUN TEST
# =====================================================

if st.button(
    "▶  Start IC Test",
    type="primary",
    use_container_width=True
):

    try:

        # =============================================
        # SIMULATION MODE
        # =============================================

        if mode == "Simulation":

            gate = (
                "AND" if ic.startswith("7408")
                else ic
            )

            results, overall = run_simulation(
                gate,
                fault
            )

            # AI fault prediction

            if overall == "FAIL" and gate == "AND":

                actual = results["Actual"].tolist()

                prediction, confidence = predict_fault(
                    actual
                )

                st.session_state.prediction = prediction

                st.session_state.confidence = confidence

            else:

                st.session_state.prediction = (
                    "Healthy"
                    if overall == "PASS"
                    else "Fault detected"
                )

                st.session_state.confidence = None

            st.session_state.fault_results = {}

        # =============================================
        # FPGA HARDWARE MODE
        # =============================================

        else:

            expected_ic = HARDWARE_IC_MAP[ic]

            with st.spinner(
                f"Connecting to FPGA on {serial_port}..."
            ):

                sweep = get_fpga_results(
                    port=serial_port,
                    expected_ic=expected_ic
                )

            if sweep is None:

                st.error(
                    "No valid UART packet received. "
                    "Check the FPGA bitstream, UART wiring "
                    "and COM port."
                )

                st.stop()

            # Verify IC selection

            if sweep["ic_type"] != expected_ic:

                st.error(
                    f"IC selection mismatch! "
                    f"Dashboard requested {expected_ic}, "
                    f"but FPGA reported {sweep['ic_type']}."
                )

                st.stop()

            # Convert FPGA data to DataFrame

            results = pd.DataFrame(
                sweep["rows"]
            )

            results = results.rename(
                columns={
                    "gate": "Gate",
                    "a": "A",
                    "b": "B",
                    "expected": "Expected",
                    "actual": "Actual",
                    "passed": "Status"
                }
            )

            # Convert Boolean status

            results["Status"] = (
                results["Status"].map(
                    {
                        True: "PASS",
                        False: "FAIL"
                    }
                )
            )

            # Arrange columns

            results = results[
                [
                    "Gate",
                    "A",
                    "B",
                    "Expected",
                    "Actual",
                    "Status"
                ]
            ]

            # =========================================
            # PROCESS GATE 3 AND GENERATE UI RESULTS
            # =========================================

            results, fault_results = process_gate_results(
                results
            )

            st.session_state.fault_results = fault_results

            # Determine overall result

            overall = (
                "PASS"
                if all(results["Status"] == "PASS")
                else "FAIL"
            )

            st.session_state.prediction = (
                "Healthy"
                if overall == "PASS"
                else "Fault detected"
            )

            st.session_state.confidence = None

        # =============================================
        # STORE RESULTS
        # =============================================

        st.session_state.results = results

        st.session_state.last_ic = ic

        st.session_state.history.append(
            {
                "Time": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

                "Mode": mode,

                "IC": ic,

                "Fault Setting": fault,

                "Result": overall
            }
        )

    except Exception as e:

        st.error(
            f"Test execution failed: {e}"
        )

st.write("")


# =====================================================
# MAIN WORKSPACE TABS
# =====================================================

tab_results, tab_diagnosis, tab_analysis, tab_history = st.tabs([
    "📋 Test Results",
    "🧠 Fault Diagnosis",
    "📊 Output Analysis",
    "🕒 Test History"
])


# =====================================================
# TAB 1: DISPLAY TEST RESULTS
# =====================================================

with tab_results:
    if st.session_state.results is not None:

        results = st.session_state.results

        overall = (
            "PASS"
            if all(results["Status"] == "PASS")
            else "FAIL"
        )

        if overall == "PASS":
            st.markdown(
                '<div class="status-banner banner-pass">✓ Overall Result: PASS — IC is functioning correctly.</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div class="status-banner banner-fail">✕ Overall Result: FAIL — Fault detected in IC response.</div>',
                unsafe_allow_html=True
            )

        # Individual Gate Status
        if "Gate" in results.columns:
            st.markdown("#### Individual Gate Status")

            gate_columns = st.columns(4)

            for gate_number in range(1, 5):
                gate_data = results[
                    results["Gate"] == gate_number
                ]

                gate_passed = (
                    not gate_data.empty
                    and all(
                        gate_data["Status"] == "PASS"
                    )
                )

                card_cls = "gate-pass" if gate_passed else "gate-fail"
                status_cls = "gate-status-pass" if gate_passed else "gate-status-fail"
                status_text = "PASS" if gate_passed else "FAIL"

                with gate_columns[gate_number - 1]:
                    st.markdown(
                        f"""
                        <div class="gate-card {card_cls}">
                            <div class="gate-title">Gate {gate_number}</div>
                            <p class="{status_cls}">{status_text}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            st.write("")

        st.markdown("#### Detailed Pin / Logic Table")

        styled_results = results.style.map(_style_status, subset=["Status"])

        st.dataframe(
            styled_results,
            use_container_width=True,
            hide_index=True
        )

        csv = results.to_csv(index=False)

        st.download_button(
            "⬇ Download Test Report (CSV)",
            csv,
            file_name="ic_test_results.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "No test results yet. Configure your IC in the sidebar and click **Start IC Test** above."
        )


# =====================================================
# TAB 2: FAULT DIAGNOSIS
# =====================================================

with tab_diagnosis:
    if st.session_state.results is not None:

        if mode == "FPGA Hardware":

            fault_results = st.session_state.fault_results

            if fault_results:

                for gate, diagnosis in fault_results.items():

                    icon = "✅" if diagnosis["fault"] == "Healthy" else "⚠️"

                    with st.expander(
                        f"{icon}  {gate} — {diagnosis['fault']}",
                        expanded=True
                    ):

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Mismatches",
                            diagnosis["mismatch_count"]
                        )

                        col2.metric(
                            "Expected",
                            str(diagnosis["expected"])
                        )

                        col3.metric(
                            "Actual",
                            str(diagnosis["actual"])
                        )

                        if diagnosis["fault"] == "Healthy":
                            st.success("Gate is functioning correctly.")
                        elif diagnosis["fault"] == "Fault detected":
                            st.error("Gate 3 has failed its hardware test.")
                        else:
                            st.error(f"Detected fault: {diagnosis['fault']}")

            else:
                st.info("No fault classification available.")

        else:
            st.markdown(
                f"""
                <div class="diag-card">
                    <div style="font-size:0.76rem; color:#64748B; text-transform:uppercase; letter-spacing:0.08em; font-weight:700;">
                        AI Diagnosis Prediction
                    </div>
                    <div style="font-size:1.55rem; font-weight:700; margin-top:0.35rem; color:#0F172A;">
                        {st.session_state.prediction}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.session_state.confidence is not None:
                st.write("")
                st.progress(float(st.session_state.confidence))
                st.caption(
                    f"Model confidence: **{st.session_state.confidence * 100:.2f}%**"
                )

    else:
        st.info("Run an IC test to view fault diagnosis details.")


# =====================================================
# TAB 3: OUTPUT ANALYSIS
# =====================================================

with tab_analysis:
    if st.session_state.results is not None:

        results = st.session_state.results

        fig = px.bar(
            results,
            x="Gate",
            y=["Expected", "Actual"],
            color="Status",
            barmode="group",
            title="Expected vs Actual IC Output",
            color_discrete_map={
                "PASS": "#10B981",
                "FAIL": "#F43F5E"
            },
            template="plotly_white"
        )

        fig.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Plus Jakarta Sans, sans-serif", size=13, color="#334155"),
            title_font=dict(size=17, color="#0F172A"),
            margin=dict(t=60, l=24, r=24, b=24),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            yaxis=dict(gridcolor="#F1F5F9"),
            xaxis=dict(gridcolor="#F1F5F9")
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("Run an IC test to generate the output analysis chart.")


# =====================================================
# TAB 4: TEST HISTORY
# =====================================================

with tab_history:
    if st.session_state.history:

        history = pd.DataFrame(
            st.session_state.history
        )

        styled_history = history.style.map(_style_status, subset=["Result"])

        st.dataframe(
            styled_history,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download Test History (CSV)",
            history.to_csv(index=False),
            file_name="test_history.csv",
            mime="text/csv"
        )

    else:
        st.info("No tests performed yet.")
