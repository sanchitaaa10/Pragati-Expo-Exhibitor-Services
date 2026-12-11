"""Streamlit interactive dashboard & live demo for Pragati Expo Exhibitor Services."""

from pathlib import Path
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentic_rag.classic_rag import ClassicRAG
from agentic_rag.pipeline import AgenticRAG
from analysis.calc import (
    CostParams,
    DEFAULT_QUERY_TYPES,
    compute_overall_comparison,
    compute_per_type_breakdown,
    compute_selective_designs,
    format_inr,
    format_lakhs,
)

st.set_page_config(
    page_title="Pragati Expo — Agentic RAG Cost-Benefit",
    page_icon="🎪",
    layout="wide",
)

# Merino (#F5EEDD), Rock Blue (#84B3CE), Venice Blue (#16587B) theme styling
st.markdown(
    """
    <style>
    .stApp {
        background-color: #F5EEDD;
        color: #16587B;
    }
    section[data-testid="stSidebar"] {
        background-color: #84B3CE;
    }
    section[data-testid="stSidebar"] * {
        color: #16587B !important;
    }
    h1, h2, h3, h4, p, label, .stMarkdown {
        color: #16587B;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 2px solid #84B3CE;
        border-radius: 10px;
        padding: 12px 16px;
    }
    div[data-testid="stMetricValue"] {
        color: #16587B;
    }
    button[data-baseweb="tab"] {
        color: #16587B !important;
        font-weight: 600;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        border-bottom-color: #16587B !important;
    }
    .stButton > button[kind="primary"] {
        background-color: #16587B;
        color: #F5EEDD;
        border: none;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #0F415C;
        color: #F5EEDD;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("103 Pragati Expo Exhibitor Services: Is Agentic RAG Worth It?")
st.caption("Interactive Cost-Benefit Calculator & Live Agentic RAG Demo (CO3 Project)")

with st.sidebar:
    st.header("Adjust Model Assumptions")
    monthly_vol = st.slider("Fair-Month Query Volume", 20_000, 120_000, 60_000, 5_000)
    esc_cost = st.slider("Human Staff Escalation Cost (Rs./wrong)", 10.0, 60.0, 30.0, 5.0)
    classic_cost = st.slider("Classic RAG Base Cost (Rs./query)", 0.15, 1.00, 0.40, 0.05)
    extra_llm_cost = st.slider("Extra LLM Call Cost (Rs./call)", 0.10, 0.60, 0.25, 0.05)
    router_lat = st.slider("Router Latency (s)", 0.0, 1.5, 0.5, 0.1)

params = CostParams(
    classic_cost_per_query=classic_cost,
    extra_llm_call_cost=extra_llm_cost,
    monthly_volume=monthly_vol,
    escalation_cost_per_wrong=esc_cost,
    router_latency_s=router_lat,
)

overall = compute_overall_comparison(DEFAULT_QUERY_TYPES, params)
per_type = compute_per_type_breakdown(DEFAULT_QUERY_TYPES, params)
designs = compute_selective_designs(DEFAULT_QUERY_TYPES, params)

tab1, tab2, tab3 = st.tabs(["Cost-Benefit Overview", "Selective Design (A vs B)", "Try a Question (Live Demo)"])

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Classic Accuracy", f"{overall['classic_acc']*100:.2f}%")
    c2.metric("Agentic Accuracy", f"{overall['agentic_acc']*100:.2f}%", f"+{overall['acc_gain_pp']:.2f} pp")
    c3.metric("Agentic Monthly Total", format_inr(overall["agentic_total_month"]), format_lakhs(overall["agentic_total_month"]))
    c4.metric("Monthly Saving vs Classic", format_inr(overall["monthly_saving"]), format_lakhs(overall["monthly_saving"]))

    st.subheader("Per-Query-Type Net Value")
    df_pt = pd.DataFrame(per_type)[
        ["name", "share", "classic_acc", "agentic_acc", "gain_pp", "extra_llm_calls", "net_value_q"]
    ]
    df_pt["share"] = (df_pt["share"] * 100).map("{:.0f}%".format)
    df_pt["classic_acc"] = (df_pt["classic_acc"] * 100).map("{:.0f}%".format)
    df_pt["agentic_acc"] = (df_pt["agentic_acc"] * 100).map("{:.0f}%".format)
    df_pt["net_value_q"] = df_pt["net_value_q"].map(lambda v: format_inr(v, decimals=2))
    df_pt.columns = ["Query Type", "Share", "Classic Acc", "Agentic Acc", "Gain (pp)", "Extra Calls", "Net Value / Query"]
    st.dataframe(df_pt, use_container_width=True, hide_index=True)

    st.bar_chart(
        pd.DataFrame(
            {"Net Value (Rs./query)": [r["net_value_q"] for r in per_type]},
            index=[r["short_name"] for r in per_type],
        ),
        color="#16587B",
    )

with tab2:
    st.subheader("Classic vs Full Agentic vs Selective Hybrid (Variant A & B)")
    rows_sd = [
        {
            "Architecture": "Classic RAG",
            "Accuracy": f"{overall['classic_acc']*100:.2f}%",
            "Avg Latency": f"{overall['classic_latency_s']:.3f} s",
            "Monthly Gen": format_inr(overall["classic_gen_month"]),
            "Monthly Escalation": format_inr(overall["classic_esc_month"]),
            "Monthly Total": format_inr(overall["classic_total_month"]),
        },
        {
            "Architecture": "Full Agentic RAG",
            "Accuracy": f"{overall['agentic_acc']*100:.2f}%",
            "Avg Latency": f"{overall['agentic_latency_s']:.3f} s",
            "Monthly Gen": format_inr(overall["agentic_gen_month"]),
            "Monthly Escalation": format_inr(overall["agentic_esc_month"]),
            "Monthly Total": format_inr(overall["agentic_total_month"]),
        },
    ]
    for key in ("variant_a_primary", "variant_a_alt", "variant_b_no_router_fee", "variant_b_with_router_fee"):
        d = designs[key]
        rows_sd.append(
            {
                "Architecture": d["name"],
                "Accuracy": f"{d['acc']*100:.2f}%",
                "Avg Latency": f"{d['latency_s']:.3f} s",
                "Monthly Gen": format_inr(d["gen_month"]),
                "Monthly Escalation": format_inr(d["esc_month"]),
                "Monthly Total": format_inr(d["total_month"]),
            }
        )
    st.dataframe(pd.DataFrame(rows_sd), use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Test Classic RAG vs Agentic RAG Live (Offline MockExpoLLM)")
    samples = [
        "What is the extra power load cost per kW?",
        "What is the balance due on invoice EXH-1088?",
        "What is the live schedule for Hall 4 today?",
        "For invoice EXH-1105, how much is due and what is the extra badge cost?",
        "Can I bring a live elephant mascot into Hall 99?",
    ]
    chosen = st.selectbox("Pick a sample question or type your own below:", samples)
    user_q = st.text_input("Exhibitor Question:", value=chosen)

    if st.button("Run Both Systems", type="primary"):
        classic = ClassicRAG()
        agentic = AgenticRAG()
        c_res = classic.answer(user_q)
        a_res = agentic.answer(user_q)

        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown("### Classic RAG")
            st.info(c_res.answer)
            st.caption(f"Cost: Rs. {c_res.cost_inr:.2f} | Latency: {c_res.latency_s:.4f} s")
        with col_r:
            st.markdown("### Agentic RAG")
            if a_res.escalated:
                st.error(f"ESCALATED — Ticket: {a_res.ticket_id}")
                st.write("**English:**", a_res.escalation_en)
                st.write("**Hindi:**", a_res.escalation_hi)
            else:
                st.success(a_res.answer)
            st.caption(f"Route: {a_res.route} | Attempts: {a_res.attempts} | Cost: Rs. {a_res.cost_inr:.2f}")
            with st.expander("Agent Execution Trace"):
                for step in a_res.trace:
                    st.write("•", step)
