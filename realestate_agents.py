"""
Real Estate Property Sales Multi-Agent Deal Desk (LangGraph + Groq openai/gpt-oss-120b)

Architecture combining 4 Multi-Agent Patterns:
1. Sales Deal Router & Orchestrator (`deal_orchestrator`): Classifies buyer/deal scenario
   and routes parallel sub-investigations to specialized 2nd-level agents.
2. Parallel Fan-Out (`Send` -> `specialist_worker`): Context-isolated 2nd-level agents
   (`valuation`, `finance`, `legal_negotiation`), each restricted to its own domain tools.
3. Deal Strategist (`deal_strategist`, Maker): Synthesizes an actionable Property Sales Deal Sheet.
4. Financial & Legal Compliance Checker (`deal_checker`, Checker / Reflection): Audits
   cash-to-close (down payment + stamp duty/GST), FOIR <= 50%, legal contingencies, and factual
   consistency; forces revision if any math or legal protection is missing.
"""

from __future__ import annotations

import operator
import os
import time
from typing import Annotated, Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from realestate_data import (
    FINANCE_TOOLS,
    LEGAL_NEGOTIATION_TOOLS,
    VALUATION_TOOLS,
)

GROQ_MODEL = "openai/gpt-oss-120b"
MAX_REVISIONS = 2


# ==============================================================================
# API KEY RESOLUTION (Streamlit Cloud st.secrets + local .env compatible)
# ==============================================================================

def resolve_groq_api_key() -> str:
    """Resolve GROQ_API_KEY from Streamlit secrets, environment variables, or .env."""
    key = ""
    try:
        import streamlit as st
        if "GROQ_API_KEY" in st.secrets:
            key = str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass

    if not key:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        for candidate in [os.path.join(base_dir, ".env"), os.path.join(os.path.dirname(base_dir), ".env")]:
            if os.path.exists(candidate):
                load_dotenv(candidate, override=False)
                break
        key = os.getenv("GROQ_API_KEY", "").strip()

    if key:
        os.environ["GROQ_API_KEY"] = key
    return key


def build_groq_model(temperature: float = 0.0, max_tokens: int = 900) -> ChatGroq:
    """Create ChatGroq client pinned to openai/gpt-oss-120b with reasoning headroom."""
    api_key = resolve_groq_api_key()
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY not found. Add it to .streamlit/secrets.toml, Streamlit Cloud Secrets, or .env."
        )
    return ChatGroq(
        model=GROQ_MODEL,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens + 700,
        reasoning_effort="low",
        max_retries=6,
    )


# ==============================================================================
# STRUCTURED OUTPUT SCHEMAS
# ==============================================================================

class SalesSubtask(BaseModel):
    specialist: Literal["valuation", "finance", "legal_negotiation"] = Field(
        description=(
            "'valuation' for property inventory lookup, CMA comps, fair market value, carpet efficiency & RERA; "
            "'finance' for mortgage EMI/FOIR eligibility, stamp duty/GST closing costs, cash gap & rental ROI; "
            "'legal_negotiation' for title/NRI/buffer-zone flags, seller concessions & competing bids."
        )
    )
    title: str = Field(description="Short 3-5 word investigation title")
    instruction: str = Field(
        description="Concrete instruction naming exact property IDs and buyer financial parameters to compute"
    )


class DealDispatchPlan(BaseModel):
    deal_type: Literal[
        "single_property_acquisition",
        "property_comparison_advisory",
        "high_risk_resale_structuring",
        "fast_close_bidding_war",
    ] = Field(description="Deal desk classification")
    deal_priority: Literal["HOT_CLOSING", "HIGH_VALUE", "DISCOVERY"] = Field(
        description="Commercial urgency based on competing bids or seller timeline"
    )
    routing_rationale: str = Field(description="One sentence explaining why these specialists are dispatched")
    subtasks: list[SalesSubtask] = Field(description="2 to 3 parallel investigations across distinct specialists")


class DealComplianceAudit(BaseModel):
    approved: bool = Field(
        description=(
            "True ONLY if the deal sheet accounts for BOTH down payment AND stamp duty/GST/closing costs "
            "against buyer liquid cash (explicitly flagging any shortfall), verifies FOIR <= 50%, includes "
            "mandatory legal contingencies for any title/RERA flags, and cites exact tool numbers."
        )
    )
    deal_quality_score: int = Field(description="Deal readiness and analytical accuracy score from 1 to 10")
    checks_passed: list[str] = Field(description="Verified financial, valuation, and legal checks passed")
    violations_or_gaps: list[str] = Field(
        description="Any cash-to-close omission, FOIR violation, missed legal contingency, or wrong number"
    )
    revision_instruction: str = Field(
        description="Specific corrective instruction if not approved, or 'None' if approved"
    )


# ==============================================================================
# GRAPH STATE
# ==============================================================================

class DealState(TypedDict):
    inquiry: str
    deal_type: str
    deal_priority: str
    routing_rationale: str
    plan: list[dict]
    specialist_reports: Annotated[list[dict], operator.add]
    deal_sheet: str
    revisions: int
    approved: bool
    deal_quality_score: int
    checks_passed: list[str]
    violations_or_gaps: list[str]
    revision_instruction: str
    trace: Annotated[list[dict], operator.add]


class WorkerPacket(TypedDict):
    inquiry: str
    specialist: str
    title: str
    instruction: str


# ==============================================================================
# GRAPH BUILDER
# ==============================================================================

def build_realestate_graph():
    """Compile and return the Real Estate Property Sales Multi-Agent StateGraph."""
    fast_model = build_groq_model(temperature=0.0, max_tokens=850)
    synth_model = build_groq_model(temperature=0.1, max_tokens=1150)

    orchestrator_llm = fast_model.with_structured_output(DealDispatchPlan)
    checker_llm = fast_model.with_structured_output(DealComplianceAudit)

    # 2nd-level domain-specialized agents
    valuation_agent = create_agent(
        model=fast_model,
        tools=VALUATION_TOOLS,
        system_prompt=(
            "You are the Property Valuation & CMA Specialist. Use your tools ONLY (never invent prices or comps). "
            "Inspect property inventory, run CMA comps, and inspect carpet efficiency/RERA status for every "
            "property mentioned. Output 4-6 concise bullet points (under 150 words) with exact Rs figures, "
            "Fair Market Value, overpricing %, and RERA/OC status."
        ),
    )

    finance_agent = create_agent(
        model=fast_model,
        tools=FINANCE_TOOLS,
        system_prompt=(
            "You are the Mortgage, Tax & Closing Cost Specialist. Always use your tools to calculate BOTH "
            "mortgage EMI/FOIR AND stamp duty/GST/closing costs for the realistic negotiated/FMV price. "
            "Explicitly compare (25% down payment + total closing costs) against the buyer's liquid cash to "
            "detect any cash shortfall! Output 4-6 concise bullet points (under 160 words) with exact numbers."
        ),
    )

    legal_negotiation_agent = create_agent(
        model=fast_model,
        tools=LEGAL_NEGOTIATION_TOOLS,
        system_prompt=(
            "You are the Legal Title & Negotiation Strategy Specialist. Use your tools ONLY to audit title/NRI/"
            "buffer-zone/arrears risks, seller flexibility/concession levers, and competing bids. "
            "Output 4-6 concise bullet points (under 150 words) detailing exact legal contingencies and concessions."
        ),
    )

    SPECIALIST_REGISTRY = {
        "valuation": ("Property Valuation & CMA Agent", valuation_agent),
        "finance": ("Mortgage, Tax & ROI Agent", finance_agent),
        "legal_negotiation": ("Title Risk & Negotiation Agent", legal_negotiation_agent),
    }

    # ------------------------------------------------------------------ Node 1
    def deal_orchestrator(state: DealState) -> dict:
        t0 = time.perf_counter()
        plan: DealDispatchPlan = orchestrator_llm.invoke(
            "You are the Senior Property Sales Deal Desk Supervisor.\n"
            "Classify the buyer deal inquiry and dispatch 2 or 3 parallel specialist investigations:\n"
            "- 'valuation': property listings, CMA comps, FMV, carpet ratio, RERA/OC\n"
            "- 'finance': EMI/FOIR eligibility, stamp duty/GST closing costs, cash-to-close gap, rental ROI\n"
            "- 'legal_negotiation': title/encumbrance/NRI/buffer flags, seller flexibility, competing offers\n\n"
            "Inquiry:\n" + state["inquiry"]
        )
        elapsed = round(time.perf_counter() - t0, 2)
        subtasks = [s.model_dump() for s in plan.subtasks]
        return {
            "deal_type": plan.deal_type,
            "deal_priority": plan.deal_priority,
            "routing_rationale": plan.routing_rationale,
            "plan": subtasks,
            "trace": [{
                "stage": "1. Deal Router & Orchestrator",
                "agent": "Sales Deal Desk Supervisor",
                "pattern": "Router + Orchestrator",
                "duration_s": elapsed,
                "tools_called": [],
                "summary": (
                    f"Priority={plan.deal_priority} | Type={plan.deal_type} | "
                    f"Dispatched {len(subtasks)} specialist(s): "
                    + ", ".join(s["specialist"] for s in subtasks)
                ),
            }],
        }

    # -------------------------------------------------------- Conditional Send
    def fan_out_specialists(state: DealState) -> list[Send]:
        return [
            Send(
                "specialist_worker",
                {
                    "inquiry": state["inquiry"],
                    "specialist": item["specialist"],
                    "title": item["title"],
                    "instruction": item["instruction"],
                },
            )
            for item in state["plan"]
        ]

    # ------------------------------------------------------------------ Node 2
    def specialist_worker(state: WorkerPacket) -> dict:
        t0 = time.perf_counter()
        spec_key = state["specialist"]
        agent_label, agent_exec = SPECIALIST_REGISTRY[spec_key]

        prompt = (
            f"Task Title: {state['title']}\n"
            f"Specific Instruction: {state['instruction']}\n\n"
            f"Buyer & Property Inquiry:\n{state['inquiry']}\n\n"
            "Call your domain tools now to verify all numbers and flags, then summarize concisely."
        )
        result = agent_exec.invoke({"messages": [HumanMessage(content=prompt)]})
        elapsed = round(time.perf_counter() - t0, 2)

        tools_called = []
        for msg in result["messages"]:
            if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
                for tc in msg.tool_calls:
                    name = tc.get("name", "unknown_tool")
                    args = tc.get("args", {})
                    arg_str = ", ".join(f"{k}={v}" for k, v in args.items()) if isinstance(args, dict) else str(args)
                    tools_called.append(f"{name}({arg_str})")

        final_text = ""
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and msg.content and not isinstance(msg, ToolMessage):
                final_text = str(msg.content).strip()
                break

        report = {
            "specialist": spec_key,
            "agent_label": agent_label,
            "title": state["title"],
            "tools_called": tools_called,
            "duration_s": elapsed,
            "findings": final_text,
        }
        return {
            "specialist_reports": [report],
            "trace": [{
                "stage": "2. Parallel Specialist Execution",
                "agent": agent_label,
                "pattern": "Parallel Specialized Worker (Context-Isolated)",
                "duration_s": elapsed,
                "tools_called": tools_called,
                "summary": f"{state['title']} -> {len(tools_called)} tool call(s) completed.",
            }],
        }

    # ------------------------------------------------------------------ Node 3
    def deal_strategist(state: DealState) -> dict:
        t0 = time.perf_counter()
        reports_text = "\n\n".join(
            f"### [{r['agent_label']}] {r['title']}\n{r['findings']}"
            for r in state["specialist_reports"]
        )

        revision_block = ""
        if state.get("revisions", 0) > 0 and state.get("violations_or_gaps"):
            revision_block = (
                "\n\nMANDATORY COMPLIANCE REVISION FEEDBACK (FIX ALL ITEMS BELOW):\n"
                + "\n".join(f"- {v}" for v in state["violations_or_gaps"])
                + f"\nAuditor Instruction: {state.get('revision_instruction', '')}\n"
            )

        prompt = (
            "You are the Property Sales Deal Strategist. Synthesize the verified specialist findings into a "
            "crisp, executive **Property Sales Deal Sheet & Negotiation Playbook** (320-450 words max).\n\n"
            "Rules:\n"
            "1. Use ONLY verified Property IDs, prices, comps, FOIR %, tax/stamp-duty figures, and legal flags.\n"
            "2. Explicitly show **Cash-to-Close Check** = (Down Payment + Stamp Duty + GST + Legal/Corpus) vs "
            "Buyer Liquid Cash; if there is a shortfall, specify the exact Rupee gap and solution (e.g., lower "
            "negotiated price, seller closing credit, or 80% LTV / bridge cash).\n"
            "3. Structure cleanly with markdown headings:\n"
            "   - **Recommended Property & Target Offer Strategy**\n"
            "   - **Valuation & Negotiation Playbook (Price + Sweeteners)**\n"
            "   - **Financing, Cash-to-Close & Tax Breakdown**\n"
            "   - **Mandatory Legal / RERA Contingencies & Closing Timeline**\n\n"
            f"Buyer Inquiry:\n{state['inquiry']}\n\n"
            f"Verified Specialist Reports:\n{reports_text}"
            f"{revision_block}"
        )
        reply = synth_model.invoke(prompt)
        elapsed = round(time.perf_counter() - t0, 2)
        rev_num = state.get("revisions", 0)
        stage_label = "3. Deal Sheet Synthesis" if rev_num == 0 else f"3b. Deal Sheet Revision #{rev_num}"
        return {
            "deal_sheet": str(reply.content).strip(),
            "trace": [{
                "stage": stage_label,
                "agent": "Property Sales Deal Strategist (Maker)",
                "pattern": "Synthesizer / Maker",
                "duration_s": elapsed,
                "tools_called": [],
                "summary": f"Generated deal sheet (revision #{rev_num}).",
            }],
        }

    # ------------------------------------------------------------------ Node 4
    def deal_checker(state: DealState) -> dict:
        t0 = time.perf_counter()
        reports_text = "\n\n".join(
            f"### {r['agent_label']} ({r['title']})\n{r['findings']}"
            for r in state["specialist_reports"]
        )
        audit: DealComplianceAudit = checker_llm.invoke(
            "You are the Real Estate Financial & Legal Compliance Auditor (Checker).\n"
            "Audit the proposed Deal Sheet against the verified specialist reports:\n"
            "1. Cash-to-Close Accuracy: Does it account for BOTH down payment AND upfront closing taxes "
            "(stamp duty + registration + GST + corpus) vs buyer liquid cash, flagging any shortfall?\n"
            "2. FOIR Eligibility: Is monthly EMI + existing EMIs within bank 50% FOIR limit?\n"
            "3. Legal Protections: Are every title/NRI/GPA/buffer-zone/RERA/arrears warnings protected by "
            "explicit closing contingencies?\n"
            "4. Factual Consistency: Do all property IDs, sq.ft, prices, and taxes match the specialist reports?\n"
            "Approve (`approved=True`) if all 4 rules are satisfied accurately; do not reject for style.\n\n"
            f"Verified Specialist Reports:\n{reports_text}\n\n"
            f"Proposed Deal Sheet:\n{state['deal_sheet']}"
        )
        elapsed = round(time.perf_counter() - t0, 2)
        next_revisions = state.get("revisions", 0) + (0 if audit.approved else 1)
        verdict = "APPROVED" if audit.approved else "REVISION REQUIRED"
        return {
            "approved": audit.approved,
            "deal_quality_score": audit.deal_quality_score,
            "checks_passed": audit.checks_passed,
            "violations_or_gaps": audit.violations_or_gaps,
            "revision_instruction": audit.revision_instruction,
            "revisions": next_revisions,
            "trace": [{
                "stage": "4. Financial & Legal Compliance Gate",
                "agent": "Deal Compliance Auditor (Checker)",
                "pattern": "Maker-Checker / Reflection",
                "duration_s": elapsed,
                "tools_called": [],
                "summary": (
                    f"{verdict} | Quality Score: {audit.deal_quality_score}/10 | "
                    f"Gaps: {len(audit.violations_or_gaps)}"
                ),
            }],
        }

    def route_after_checker(state: DealState) -> str:
        if state["approved"]:
            return "done"
        if state["revisions"] > MAX_REVISIONS:
            return "done"
        return "revise"

    builder = StateGraph(DealState)
    builder.add_node("deal_orchestrator", deal_orchestrator)
    builder.add_node("specialist_worker", specialist_worker)
    builder.add_node("deal_strategist", deal_strategist)
    builder.add_node("deal_checker", deal_checker)

    builder.add_edge(START, "deal_orchestrator")
    builder.add_conditional_edges("deal_orchestrator", fan_out_specialists, ["specialist_worker"])
    builder.add_edge("specialist_worker", "deal_strategist")
    builder.add_edge("deal_strategist", "deal_checker")
    builder.add_conditional_edges(
        "deal_checker",
        route_after_checker,
        {"revise": "deal_strategist", "done": END},
    )
    return builder.compile()


def run_property_deal_desk(inquiry_text: str) -> dict:
    """Execute the Real Estate Property Sales multi-agent graph and return state + runtime."""
    t0 = time.perf_counter()
    graph = build_realestate_graph()
    initial_state: DealState = {
        "inquiry": inquiry_text,
        "deal_type": "",
        "deal_priority": "",
        "routing_rationale": "",
        "plan": [],
        "specialist_reports": [],
        "deal_sheet": "",
        "revisions": 0,
        "approved": False,
        "deal_quality_score": 0,
        "checks_passed": [],
        "violations_or_gaps": [],
        "revision_instruction": "",
        "trace": [],
    }
    result = graph.invoke(initial_state)
    result["total_duration_s"] = round(time.perf_counter() - t0, 2)
    return result
