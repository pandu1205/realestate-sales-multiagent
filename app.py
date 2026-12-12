"""
PropPulse AI — Real Estate Property Sales Multi-Agent Deal Desk
Streamlit Application powered by LangGraph + Groq (openai/gpt-oss-120b)
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from realestate_agents import GROQ_MODEL, resolve_groq_api_key, run_property_deal_desk
from realestate_data import (
    CMA_COMPS,
    LEGAL_AND_SELLER_INTEL,
    PRESET_SCENARIOS,
    PROPERTIES,
)

st.set_page_config(
    page_title="PropPulse AI | Property Sales Multi-Agent Deal Desk",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .deal-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #064e3b 100%);
        padding: 1.25rem 1.5rem;
        border-radius: 12px;
        border: 1px solid #334155;
        color: #f8fafc;
        margin-bottom: 1rem;
    }
    .deal-banner h1 {
        margin: 0;
        font-size: 1.65rem;
        color: #f8fafc;
    }
    .deal-banner p {
        margin: 0.35rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.95rem;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 0.65rem;
    }
    .deal-badge {
        background: rgba(16, 185, 129, 0.16);
        border: 1px solid rgba(52, 211, 153, 0.45);
        color: #6ee7b7;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# HEADER BANNER
# ==============================================================================

st.markdown(
    f"""
    <div class="deal-banner">
        <h1>🏢 PropPulse AI — Real Estate Property Sales Multi-Agent Deal Desk</h1>
        <p>Automated Valuation, Mortgage/Tax Structuring & Title Compliance powered by LangGraph + Groq <code>{GROQ_MODEL}</code></p>
        <div class="badge-row">
            <span class="deal-badge">1. Router + Orchestrator</span>
            <span class="deal-badge">2. Parallel Fan-Out (LangGraph Send)</span>
            <span class="deal-badge">3. Tool-Isolated 2nd-Level Specialists</span>
            <span class="deal-badge">4. Financial & Legal Maker-Checker</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# SIDEBAR: ENGINE STATUS & LIVE INVENTORY INSPECTOR
# ==============================================================================

with st.sidebar:
    st.header("Engine & Model Status")
    groq_ok = bool(resolve_groq_api_key())
    if groq_ok:
        st.success(f"Groq API Connected\nModel: `{GROQ_MODEL}`")
    else:
        st.error("GROQ_API_KEY missing! Configure `.streamlit/secrets.toml`, Streamlit Cloud Secrets, or `.env`.")

    st.markdown("---")
    st.subheader("Why Multi-Agent for Property Sales?")
    st.markdown(
        """
        - **Parallel Speed**: Valuation/CMA, Mortgage/Tax, and Legal/Negotiation run concurrently via LangGraph `Send`.
        - **Strict Tool Specialization**: Each 2nd-level agent sees only its domain tools—preventing tax math errors or skipped title checks.
        - **Cash-to-Close & FOIR Safety Gate**: The Maker-Checker catches hidden shortfalls (down payment + stamp duty + GST vs liquid cash) and missing NRI/RERA contingencies.
        - **Context Isolation**: Workers focus exclusively on their assigned slice without prompt bloat.
        """
    )

    st.markdown("---")
    st.subheader("Live Deal Desk Data")
    with st.expander("CMA Comps & Fair Market Values", expanded=False):
        for pid, c in CMA_COMPS.items():
            st.markdown(f"**{pid}** ({c['micro_market']})")
            st.caption(f"FMV: Rs {c['fair_market_value_inr']:,} (Rs {c['fair_market_psf']:,}/sqft) | Overpriced: +{c['overpricing_gap_pct']}%")
    with st.expander("Legal Flags & Seller Concessions", expanded=False):
        for pid, l in LEGAL_AND_SELLER_INTEL.items():
            st.markdown(f"**{pid}** — Risk: `{l['legal_risk'].split('(')[0].strip()}`")
            st.caption(f"Seller: {l['seller_flexibility']}")

# ==============================================================================
# LIVE PROPERTY INVENTORY BOARD
# ==============================================================================

st.subheader("Active Property Inventory & Market Snapshot")

inv_rows = []
for pid, p in PROPERTIES.items():
    cma = CMA_COMPS.get(pid, {})
    leg = LEGAL_AND_SELLER_INTEL.get(pid, {})
    inv_rows.append(
        {
            "Property ID": pid,
            "Project & Unit": p["name"],
            "Micro-Market": p["micro_market"],
            "Area (Sq.Ft)": p["area_sqft"],
            "Asking Price": f"Rs {p['asking_price_inr'] / 1e7:.2f} Cr",
            "CMA Fair Value": f"Rs {cma.get('fair_market_value_inr', 0) / 1e7:.2f} Cr",
            "Status": p["status"],
            "Legal Risk": leg.get("legal_risk", "-").split("(")[0].strip(),
        }
    )

st.dataframe(pd.DataFrame(inv_rows), use_container_width=True, hide_index=True)

# ==============================================================================
# DEAL DESK INPUT
# ==============================================================================

st.subheader("Launch Property Deal Advisory")

col_left, col_right = st.columns([3, 1])
with col_right:
    input_mode = st.radio("Inquiry Source", ["Preset Deal Scenario", "Custom Buyer Brief"], horizontal=False)

if input_mode == "Preset Deal Scenario":
    with col_left:
        selected = st.selectbox("Select a Property Sales Deal Scenario:", list(PRESET_SCENARIOS.keys()))
    inquiry_text = st.text_area(
        "Buyer & Property Brief (editable):",
        value=PRESET_SCENARIOS[selected],
        height=120,
    )
else:
    with col_left:
        st.info(
            "Enter buyer income, existing EMIs, liquid cash, and target Property ID(s) "
            "(PROP-HYD-101, PROP-HYD-102, PROP-HYD-103, PROP-BLR-201)."
        )
    inquiry_text = st.text_area(
        "Custom Buyer Brief:",
        placeholder="Example: Buyer earns Rs 6,50,000/mo net with Rs 1.35 Cr liquid cash and wants PROP-HYD-101...",
        height=120,
    )

run_btn = st.button("🏢 Run Multi-Agent Property Deal Desk", type="primary", use_container_width=True)

if run_btn:
    if not groq_ok:
        st.error("GROQ_API_KEY missing. Configure `.streamlit/secrets.toml` or `.env`.")
        st.stop()
    if not inquiry_text.strip():
        st.warning("Please enter a buyer & property brief.")
        st.stop()

    with st.status("Executing Property Sales Multi-Agent Pipeline on Groq `openai/gpt-oss-120b`...", expanded=True) as status:
        st.write("1️⃣ **Deal Router & Orchestrator** classifying deal complexity and dispatching specialists...")
        st.write("2️⃣ **Parallel Specialists** (Valuation/CMA, Mortgage/Tax, Title/Negotiation) querying isolated tools...")
        st.write("3️⃣ **Deal Strategist** drafting playbook & **Compliance Checker** auditing cash-to-close, FOIR, and title safety...")
        result = run_property_deal_desk(inquiry_text.strip())
        status.update(
            label=f"Deal Sheet Ready in {result['total_duration_s']}s • Compliance Gate: "
            + ("APPROVED ✅" if result["approved"] else "NEEDS BROKER REVIEW ⚠️"),
            state="complete",
            expanded=False,
        )
    st.session_state["deal_result"] = result

# ==============================================================================
# RESULTS DASHBOARD
# ==============================================================================

if "deal_result" in st.session_state:
    res = st.session_state["deal_result"]

    st.markdown("---")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Deal Priority", res["deal_priority"])
    k2.metric("Specialists Run", len(res["specialist_reports"]))
    k3.metric("Deal Quality Score", f"{res['deal_quality_score']}/10")
    k4.metric("Checker Revisions", res["revisions"])
    k5.metric("Total Runtime", f"{res['total_duration_s']} s")

    t_sheet, t_specs, t_arch = st.tabs(
        [
            "📑 Deal Sheet & Compliance Audit",
            "🔍 Parallel Specialist Findings & Tool Calls",
            "🕸️ Multi-Agent Telemetry & Architecture",
        ]
    )

    with t_sheet:
        c_main, c_side = st.columns([2.2, 1])
        with c_main:
            st.markdown("### Executive Property Sales Deal Sheet & Negotiation Playbook")
            st.markdown(res["deal_sheet"])
        with c_side:
            st.markdown("### Financial & Legal Compliance Gate")
            if res["approved"]:
                st.success(f"**APPROVED** (Score: {res['deal_quality_score']}/10)")
            else:
                st.warning(f"**MAX REVISIONS REACHED — BROKER REVIEW NEEDED** (Score: {res['deal_quality_score']}/10)")
            st.caption(f"**Deal Type:** `{res['deal_type']}`")
            st.caption(f"**Routing Rationale:** {res['routing_rationale']}")

            st.markdown("**Verified Checks Passed:**")
            for chk in res.get("checks_passed", []):
                st.markdown(f"- ✅ {chk}")

            if res.get("violations_or_gaps"):
                st.markdown("**Flagged Gaps / Risks:**")
                for gap in res["violations_or_gaps"]:
                    st.markdown(f"- ⚠️ {gap}")

    with t_specs:
        st.markdown("### Context-Isolated Parallel Specialist Reports")
        st.caption("Each specialist executed concurrently via LangGraph `Send` with strict subdomain tool isolation.")
        for rep in res["specialist_reports"]:
            with st.expander(
                f"{rep['agent_label']} — {rep['title']} ({rep['duration_s']}s • {len(rep['tools_called'])} tool calls)",
                expanded=True,
            ):
                if rep["tools_called"]:
                    st.markdown("**Tools Invoked:** " + " · ".join(f"`{t}`" for t in rep["tools_called"]))
                st.markdown(rep["findings"])

    with t_arch:
        st.markdown("### Multi-Agent Execution Trace")
        trace_df = pd.DataFrame(
            [
                {
                    "Stage": t["stage"],
                    "Agent": t["agent"],
                    "Pattern": t["pattern"],
                    "Duration (s)": t["duration_s"],
                    "Tools": ", ".join(t["tools_called"]) if t["tools_called"] else "Structured LLM / Synthesis",
                    "Summary": t["summary"],
                }
                for t in res["trace"]
            ]
        )
        st.dataframe(trace_df, use_container_width=True, hide_index=True)

        st.markdown("### LangGraph Architecture")
        st.code(
            """
START
  │
  ▼
[1. deal_orchestrator]  ──(Router + Orchestrator: classifies deal & plans parallel checks)
  │
  ├──(Send)──► [2a. Property Valuation & CMA Agent]     (Tools: inventory, CMA comps, RERA/specs)
  ├──(Send)──► [2b. Mortgage, Tax & ROI Agent]          (Tools: EMI/FOIR, stamp duty/GST, ROI)
  └──(Send)──► [2c. Title Risk & Negotiation Agent]     (Tools: title/NRI/buffer, seller flex, bids)
  │
  ▼ (All parallel workers join)
[3. deal_strategist] ◄────────────────────────────┐
  │                                               │ (If cash-to-close gap, FOIR >50%, or legal
  ▼                                               │  contingency missing, loop up to 2 revisions)
[4. deal_checker] ────────(Maker-Checker Gate)────┘
  │
  ▼ (APPROVED)
 END
            """.strip(),
            language="text",
        )
