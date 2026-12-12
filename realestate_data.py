"""
Real Estate Property Sales Operational Data & Domain-Isolated Tools.

Each specialist agent receives ONLY the tools for its subdomain:
1. Property Valuation & Inventory Tools (CMA comps, RERA/OC, specs)
2. Mortgage, Tax & ROI Tools (EMI/FOIR eligibility, Stamp Duty/GST, Rental Yield)
3. Legal Title, Seller Motivation & Offer Benchmark Tools (Encumbrances, concessions, competing bids)
"""

from __future__ import annotations

from langchain_core.tools import tool

# ==============================================================================
# LIVE PROPERTY INVENTORY & MARKET DATA (Hyderabad & Bengaluru Prime Corridors)
# ==============================================================================

PROPERTIES = {
    "PROP-HYD-101": {
        "id": "PROP-HYD-101",
        "name": "Skyline Crest Tower B - Unit 1804",
        "micro_market": "Kokapet / Neopolis, Hyderabad",
        "type": "4 BHK Luxury Sky Villa",
        "area_sqft": 3450,
        "carpet_sqft": 2480,
        "asking_price_inr": 44850000,  # 4.485 Cr (13,000/sqft)
        "asking_psf": 13000,
        "status": "Ready-to-Move (OC Received)",
        "rera_id": "P02400005112",
        "age_years": 0.5,
        "facing_floor": "East-facing, 18th of 32 floors, 3 covered car parks",
        "monthly_maintenance_inr": 17250,
        "expected_monthly_rent_inr": 135000,
    },
    "PROP-HYD-102": {
        "id": "PROP-HYD-102",
        "name": "Verdant Greens Residences - Villa 14",
        "micro_market": "Tellapur / Financial District West, Hyderabad",
        "type": "4 BHK Triplex Gated Villa",
        "area_sqft": 3800,
        "carpet_sqft": 2950,
        "asking_price_inr": 47500000,  # 4.75 Cr (12,500/sqft)
        "asking_psf": 12500,
        "status": "Under-Construction (Possession in 14 months)",
        "rera_id": "P02400006891",
        "age_years": 0,
        "facing_floor": "North-facing corner plot (310 sq.yd), 2 car parks",
        "monthly_maintenance_inr": 15000,
        "expected_monthly_rent_inr": 145000,
    },
    "PROP-HYD-103": {
        "id": "PROP-HYD-103",
        "name": "Aurelia Heights - Unit 902",
        "micro_market": "Jubilee Hills Road No. 45, Hyderabad",
        "type": "3 BHK Boutique Residence (Resale)",
        "area_sqft": 2650,
        "carpet_sqft": 2020,
        "asking_price_inr": 42400000,  # 4.24 Cr (16,000/sqft)
        "asking_psf": 16000,
        "status": "Ready-to-Move (Resale, 6 years old)",
        "rera_id": "Pre-RERA OC (2020)",
        "age_years": 6.0,
        "facing_floor": "North-East corner, 9th of 12 floors, 2 car parks",
        "monthly_maintenance_inr": 14000,
        "expected_monthly_rent_inr": 120000,
    },
    "PROP-BLR-201": {
        "id": "PROP-BLR-201",
        "name": "Crestwood Lakeview - Unit 1402",
        "micro_market": "Whitefield / Varthur Main Road, Bengaluru",
        "type": "3.5 BHK Smart Apartment",
        "area_sqft": 2400,
        "carpet_sqft": 1720,
        "asking_price_inr": 31200000,  # 3.12 Cr (13,000/sqft)
        "asking_psf": 13000,
        "status": "Ready-to-Move (OC Received)",
        "rera_id": "PRM/KA/RERA/1251/446/PR/210319",
        "age_years": 1.0,
        "facing_floor": "Lake-facing East, 14th floor, 2 car parks",
        "monthly_maintenance_inr": 13200,
        "expected_monthly_rent_inr": 98000,
    },
}

CMA_COMPS = {
    "PROP-HYD-101": {
        "micro_market": "Kokapet / Neopolis",
        "recent_closed_comps": [
            "Unit 1602 same tower (3450 sqft, East): closed 2 weeks ago at Rs 12,150/sqft (Rs 4.19 Cr)",
            "My Home Nishada Unit 1504 (3500 sqft): closed last month at Rs 12,300/sqft",
            "Prestige Beverly Hills 3400 sqft: closed at Rs 11,900/sqft",
        ],
        "fair_market_psf": 12200,
        "fair_market_value_inr": 42090000,  # ~4.21 Cr
        "overpricing_gap_pct": 6.5,
        "yoy_appreciation_pct": 11.4,
    },
    "PROP-HYD-102": {
        "micro_market": "Tellapur / Financial District West",
        "recent_closed_comps": [
            "Villa 09 same project (3800 sqft): closed at Rs 11,800/sqft (Rs 4.48 Cr)",
            "Aparna Western Meadows 3750 sqft: closed at Rs 11,650/sqft",
        ],
        "fair_market_psf": 11750,
        "fair_market_value_inr": 44650000,  # ~4.465 Cr
        "overpricing_gap_pct": 6.4,
        "yoy_appreciation_pct": 12.8,
    },
    "PROP-HYD-103": {
        "micro_market": "Jubilee Hills",
        "recent_closed_comps": [
            "Boutique 3BHK Road No 36 (2500 sqft, 5 yrs old): closed at Rs 15,200/sqft",
            "Rd 45 Resale (2700 sqft): closed at Rs 15,400/sqft",
        ],
        "fair_market_psf": 15300,
        "fair_market_value_inr": 40545000,  # ~4.055 Cr
        "overpricing_gap_pct": 4.6,
        "yoy_appreciation_pct": 8.2,
    },
    "PROP-BLR-201": {
        "micro_market": "Whitefield / Varthur",
        "recent_closed_comps": [
            "Unit 1104 same tower (2400 sqft): closed at Rs 12,250/sqft (Rs 2.94 Cr)",
            "Prestige Serenity Shores 2420 sqft: closed at Rs 12,400/sqft",
        ],
        "fair_market_psf": 12300,
        "fair_market_value_inr": 29520000,  # ~2.952 Cr
        "overpricing_gap_pct": 5.7,
        "yoy_appreciation_pct": 10.5,
    },
}

LEGAL_AND_SELLER_INTEL = {
    "PROP-HYD-101": {
        "title_status": "CLEAR — Freehold, OC issued Oct 2025, HDFC/SBI APF approved, zero encumbrances",
        "legal_risk": "LOW (Builder unsold inventory unit; verify club membership & corpus fund inclusion)",
        "seller_profile": "Developer direct inventory (quarterly sales target pressure in December)",
        "seller_flexibility": "Can concede 5-6% on base price OR waive Rs 12 Lakh club + 2nd/3rd parking charges (worth Rs 18 Lakh) for 30-day closing",
        "competing_offers": "1 lukewarm NRI inquiry at Rs 4.10 Cr (rejected); no active competing token yet",
    },
    "PROP-HYD-102": {
        "title_status": "CONDITIONAL — RERA registered, HMDA approved, but construction is 68% complete (Phase 2 stormwater drain NOC pending)",
        "legal_risk": "MEDIUM (Under-construction delivery risk + 5% GST applies; requires RERA delay-penalty addendum & escrow verification)",
        "seller_profile": "Developer + Investor landowner share unit (landowner wants quick liquidity)",
        "seller_flexibility": "Landowner share willing to close at Rs 4.40 Cr with 40% down in 45 days",
        "competing_offers": "2 site visits scheduled this weekend; moderate demand",
    },
    "PROP-HYD-103": {
        "title_status": "WARNING — RESALE FAMILY PARTITION: 2 co-owners (one lives in US, needs notarized/apostilled GPA); minor society maintenance arrear of Rs 2.4 Lakh",
        "legal_risk": "HIGH (Must mandate apostilled Power of Attorney verification, 1% TDS Form 26QB / NRI 20%+ TDS compliance check under Sec 195 if seller is NRI, and society NOC clearing Rs 2.4L arrears before registration!)",
        "seller_profile": "Individual family sellers relocating abroad; eager to close before Jan 15",
        "seller_flexibility": "Willing to drop to Rs 3.98 - 4.05 Cr for a clean cash-backed fast closing",
        "competing_offers": "Competing offer at Rs 3.95 Cr contingent on 90-day bank loan",
    },
    "PROP-BLR-201": {
        "title_status": "WARNING — A-Khata verified & OC received, HOWEVER 15-meter buffer zone survey near Varthur Lake requires BBMP NOC re-confirmation",
        "legal_risk": "MEDIUM-HIGH (Require independent legal opinion on NGT lake buffer compliance + Bescom/BWSSB completion certificate before releasing >10% token)",
        "seller_profile": "Tech executive relocating to Singapore; needs sale closed within 45 days",
        "seller_flexibility": "Will accept Rs 2.92 - 2.98 Cr + include Rs 8 Lakh custom woodwork/appliances",
        "competing_offers": "Competing bid at Rs 2.90 Cr from a cash buyer",
    },
}

TAX_RULES_BY_CITY = {
    "Hyderabad": {
        "stamp_duty_and_reg_pct": 7.5,  # 4% stamp + 1.5% transfer + 0.5% reg + 1.5% misc approx in Telangana
        "gst_ready_to_move_pct": 0.0,
        "gst_under_construction_pct": 5.0,
        "legal_and_corpus_est_inr": 350000,
    },
    "Bengaluru": {
        "stamp_duty_and_reg_pct": 6.6,  # 5.6% stamp/surcharge + 1% reg for >45L in Karnataka
        "gst_ready_to_move_pct": 0.0,
        "gst_under_construction_pct": 5.0,
        "legal_and_corpus_est_inr": 300000,
    },
}


# ==============================================================================
# SPECIALIST TOOLSET 1: PROPERTY VALUATION & CMA TOOLS
# ==============================================================================

@tool
def search_property_inventory(query: str) -> str:
    """Search active luxury/mid-market property listings by ID, city (Hyderabad/Bengaluru),
    micro-market, BHK, or status (Ready-to-Move / Under-Construction)."""
    q = query.strip().lower()
    matches = []
    for pid, p in PROPERTIES.items():
        blob = " ".join(str(v).lower() for v in p.values())
        if q in ("all", "") or any(tok in blob for tok in q.split()):
            matches.append(
                f"{pid}: {p['name']} | {p['micro_market']} | {p['type']} | {p['area_sqft']} sqft "
                f"(Carpet: {p['carpet_sqft']} sqft) | Asking: Rs {p['asking_price_inr']:,} "
                f"(Rs {p['asking_psf']:,}/sqft) | Status: {p['status']} | RERA: {p['rera_id']}"
            )
    if not matches:
        return "No matching properties. Available IDs: " + ", ".join(PROPERTIES.keys())
    return "\n".join(matches)


@tool
def get_comparable_sales_cma(property_id: str) -> str:
    """Retrieve Comparable Market Analysis (CMA) recent closed transactions, fair market value,
    overpricing gap percentage, and YoY appreciation for a property ID (e.g., PROP-HYD-101)."""
    pid = property_id.strip().upper()
    if pid not in CMA_COMPS:
        return f"No CMA found for '{property_id}'. Available: {', '.join(CMA_COMPS.keys())}"
    c = CMA_COMPS[pid]
    p = PROPERTIES[pid]
    comps_str = "\n  - ".join(c["recent_closed_comps"])
    return (
        f"CMA Report for {pid} ({p['name']}):\n"
        f"Asking: Rs {p['asking_price_inr']:,} (Rs {p['asking_psf']:,}/sqft)\n"
        f"Fair Market Value (FMV): Rs {c['fair_market_value_inr']:,} (Rs {c['fair_market_psf']:,}/sqft)\n"
        f"Overpricing Premium vs Comps: +{c['overpricing_gap_pct']}%\n"
        f"Micro-market YoY Appreciation: {c['yoy_appreciation_pct']}%\n"
        f"Recent Closed Comps:\n  - {comps_str}"
    )


@tool
def inspect_property_specs_and_rera(property_id: str) -> str:
    """Inspect detailed physical specs, carpet-to-super-built-up efficiency ratio, RERA ID,
    parking, maintenance, and expected monthly rental for a property ID."""
    pid = property_id.strip().upper()
    if pid not in PROPERTIES:
        return f"Unknown property '{property_id}'."
    p = PROPERTIES[pid]
    eff = round((p["carpet_sqft"] / p["area_sqft"]) * 100, 1)
    return (
        f"Specs for {pid} ({p['name']}):\n"
        f"Carpet Efficiency: {eff}% ({p['carpet_sqft']} / {p['area_sqft']} sqft)\n"
        f"Facing & Parking: {p['facing_floor']}\n"
        f"Status: {p['status']} | Age: {p['age_years']} yrs | RERA: {p['rera_id']}\n"
        f"Monthly Maintenance: Rs {p['monthly_maintenance_inr']:,} | Expected Rent: Rs {p['expected_monthly_rent_inr']:,}/mo"
    )


VALUATION_TOOLS = [search_property_inventory, get_comparable_sales_cma, inspect_property_specs_and_rera]


# ==============================================================================
# SPECIALIST TOOLSET 2: MORTGAGE, TAX & ROI TOOLS
# ==============================================================================

@tool
def calculate_mortgage_and_foir(
    target_price_inr: int,
    liquid_cash_inr: int,
    monthly_net_income_inr: int,
    existing_monthly_emis_inr: int = 0,
    annual_interest_rate_pct: float = 8.65,
    tenure_years: int = 20,
) -> str:
    """Calculate home loan amount needed, monthly EMI, FOIR (Fixed Obligation to Income Ratio),
    maximum bank-eligible loan (at 50% FOIR cap), and whether liquid cash covers down payment."""
    # Typical bank LTV cap: 75% for loans > Rs 75 Lakh
    max_bank_ltv_loan = int(target_price_inr * 0.75)
    min_down_payment_25pct = target_price_inr - max_bank_ltv_loan
    loan_needed = max(0, target_price_inr - liquid_cash_inr)

    r = (annual_interest_rate_pct / 100.0) / 12.0
    n = tenure_years * 12
    emi_factor = (r * ((1 + r) ** n)) / (((1 + r) ** n) - 1)

    # Calculate EMI for the requested loan (capped or exact)
    emi_needed = int(round(loan_needed * emi_factor))
    total_obligations = existing_monthly_emis_inr + emi_needed
    foir_pct = round((total_obligations / max(1, monthly_net_income_inr)) * 100, 1)

    max_allowed_emi = max(0, int(monthly_net_income_inr * 0.50) - existing_monthly_emis_inr)
    max_foir_loan = int(max_allowed_emi / emi_factor)
    effective_max_loan = min(max_bank_ltv_loan, max_foir_loan)

    return (
        f"Mortgage & Affordability Analysis (Price Rs {target_price_inr:,}, Rate {annual_interest_rate_pct}%, {tenure_years}y):\n"
        f"- Minimum 25% Down Payment (RBI 75% LTV rule): Rs {min_down_payment_25pct:,}\n"
        f"- Buyer Liquid Cash Available: Rs {liquid_cash_inr:,}\n"
        f"- Loan Needed (if all cash used for price): Rs {loan_needed:,}\n"
        f"- Estimated Monthly EMI on Rs {loan_needed:,}: Rs {emi_needed:,}/mo\n"
        f"- Resulting FOIR (with Rs {existing_monthly_emis_inr:,} existing EMIs): {foir_pct}% (Bank safe cap <= 50.0%)\n"
        f"- Max Bank-Eligible Loan (LTV & 50% FOIR combined): Rs {effective_max_loan:,}"
    )


@tool
def estimate_closing_costs_and_taxes(property_id: str, negotiated_price_inr: int) -> str:
    """Compute exact Stamp Duty, Registration, GST (0% for OC Ready-to-Move, 5% for Under-Construction),
    legal/corpus charges, and total all-in acquisition cost for a property ID and price."""
    pid = property_id.strip().upper()
    if pid not in PROPERTIES:
        return f"Unknown property '{property_id}'."
    p = PROPERTIES[pid]
    city = "Bengaluru" if "BLR" in pid else "Hyderabad"
    rules = TAX_RULES_BY_CITY[city]
    is_under_const = "Under-Construction" in p["status"]
    gst_pct = rules["gst_under_construction_pct"] if is_under_const else rules["gst_ready_to_move_pct"]

    stamp_reg = int(round(negotiated_price_inr * (rules["stamp_duty_and_reg_pct"] / 100.0)))
    gst_amt = int(round(negotiated_price_inr * (gst_pct / 100.0)))
    corpus = rules["legal_and_corpus_est_inr"]
    total_closing = stamp_reg + gst_amt + corpus
    all_in_cost = negotiated_price_inr + total_closing

    return (
        f"Closing Cost & Tax Sheet for {pid} ({city}, {p['status']}) at Rs {negotiated_price_inr:,}:\n"
        f"- Stamp Duty & Registration ({rules['stamp_duty_and_reg_pct']}%): Rs {stamp_reg:,}\n"
        f"- GST ({gst_pct}%): Rs {gst_amt:,}\n"
        f"- Society Corpus, Legal & Documentation Est.: Rs {corpus:,}\n"
        f"- Total Upfront Closing Costs (non-loanable cash): Rs {total_closing:,}\n"
        f"- TOTAL ALL-IN ACQUISITION COST: Rs {all_in_cost:,}"
    )


@tool
def project_rental_yield_and_roi(property_id: str, negotiated_price_inr: int) -> str:
    """Project gross & net rental yield, annual maintenance drag, and 5-year estimated equity value."""
    pid = property_id.strip().upper()
    if pid not in PROPERTIES or pid not in CMA_COMPS:
        return f"Unknown property '{property_id}'."
    p = PROPERTIES[pid]
    c = CMA_COMPS[pid]
    annual_rent = p["expected_monthly_rent_inr"] * 12
    annual_maint = p["monthly_maintenance_inr"] * 12
    gross_yield = round((annual_rent / negotiated_price_inr) * 100, 2)
    net_yield = round(((annual_rent - annual_maint) / negotiated_price_inr) * 100, 2)
    cagr = min(c["yoy_appreciation_pct"], 9.5) / 100.0
    val_5yr = int(round(negotiated_price_inr * ((1 + cagr) ** 5)))
    return (
        f"Investment & Yield Projection for {pid} at Rs {negotiated_price_inr:,}:\n"
        f"- Expected Rent: Rs {p['expected_monthly_rent_inr']:,}/mo (Rs {annual_rent:,}/yr)\n"
        f"- Gross Rental Yield: {gross_yield}% | Net Yield (after maintenance): {net_yield}%\n"
        f"- Conservative 5-Yr Projected Value (@ {round(cagr*100, 1)}% CAGR): Rs {val_5yr:,}"
    )


FINANCE_TOOLS = [calculate_mortgage_and_foir, estimate_closing_costs_and_taxes, project_rental_yield_and_roi]


# ==============================================================================
# SPECIALIST TOOLSET 3: LEGAL TITLE, SELLER MOTIVATION & OFFER TOOLS
# ==============================================================================

@tool
def check_title_and_legal_flags(property_id: str) -> str:
    """Check title deed clarity, OC/RERA legal issues, NRI TDS / GPA risks, buffer zone NOCs,
    or society arrears for a property ID."""
    pid = property_id.strip().upper()
    if pid not in LEGAL_AND_SELLER_INTEL:
        return f"No legal record for '{property_id}'."
    info = LEGAL_AND_SELLER_INTEL[pid]
    return (
        f"Legal & Title Audit for {pid}:\n"
        f"- Title Status: {info['title_status']}\n"
        f"- Risk Level & Required Contingencies: {info['legal_risk']}"
    )


@tool
def evaluate_seller_flexibility_and_incentives(property_id: str) -> str:
    """Assess seller urgency, price concession floor, and non-price sweeteners (club waiver,
    parking credits, furnishings, fast-close terms) for a property ID."""
    pid = property_id.strip().upper()
    if pid not in LEGAL_AND_SELLER_INTEL:
        return f"No seller intel for '{property_id}'."
    info = LEGAL_AND_SELLER_INTEL[pid]
    return (
        f"Seller Motivation & Concession Intel for {pid}:\n"
        f"- Seller Profile: {info['seller_profile']}\n"
        f"- Expected Flexibility & Sweeteners: {info['seller_flexibility']}"
    )


@tool
def benchmark_competing_offers(property_id: str) -> str:
    """Check competing active bids, buyer leverage, and closing-speed advantages for a property ID."""
    pid = property_id.strip().upper()
    if pid not in LEGAL_AND_SELLER_INTEL:
        return f"No competing-bid intel for '{property_id}'."
    info = LEGAL_AND_SELLER_INTEL[pid]
    return (
        f"Competing Offer & Leverage Intel for {pid}:\n"
        f"- Active Competition: {info['competing_offers']}"
    )


LEGAL_NEGOTIATION_TOOLS = [
    check_title_and_legal_flags,
    evaluate_seller_flexibility_and_incentives,
    benchmark_competing_offers,
]


# ==============================================================================
# PRESET PROPERTY SALES SCENARIOS
# ==============================================================================

PRESET_SCENARIOS = {
    "1. Luxury Ready-to-Move Purchase & Negotiation (PROP-HYD-101)": (
        "BUYER PROFILE: Senior Tech VP (Net monthly income Rs 7,50,000, existing car EMI Rs 45,000/mo, "
        "liquid cash Rs 1,25,00,000). Wants to buy PROP-HYD-101 (Skyline Crest Tower B - Unit 1804, Kokapet, "
        "asking Rs 4.485 Cr). Evaluate fair market value vs comps, check if Rs 1.25 Cr liquid cash actually "
        "covers BOTH the 25% down payment AND Hyderabad stamp duty/closing costs, check FOIR eligibility, "
        "and craft a winning counter-offer + closing plan."
    ),
    "2. Head-to-Head Comparison: Ready vs Under-Construction (PROP-HYD-101 vs PROP-HYD-102)": (
        "BUYER PROFILE: Dual-income surgeon & architect couple (Combined net monthly income Rs 9,00,000, "
        "no existing EMIs, liquid cash Rs 1,55,00,000). Torn between PROP-HYD-101 (Kokapet 4BHK Ready-to-Move, "
        "asking Rs 4.485 Cr) and PROP-HYD-102 (Tellapur Villa Under-Construction, asking Rs 4.75 Cr). Compare "
        "CMA valuation, GST + stamp duty tax impact, RERA/construction risk, rental yield, and recommend the "
        "best deal with exact target offer price."
    ),
    "3. High-Risk Resale with NRI Seller & Arrears (PROP-HYD-103)": (
        "BUYER PROFILE: Business owner with Rs 1,40,00,000 liquid cash and Rs 8,20,000/mo net income (existing "
        "EMI Rs 80,000/mo). Wants to make an aggressive offer on PROP-HYD-103 (Jubilee Hills Road No. 45 Resale, "
        "asking Rs 4.24 Cr) to beat a competing Rs 3.95 Cr contingent bid. Audit title/NRI GPA/TDS/arrears risks, "
        "verify cash-to-close + FOIR, and structure a legally protected winning offer."
    ),
    "4. Bengaluru Lakeview Fast-Close & Buffer-Zone Audit (PROP-BLR-201)": (
        "BUYER PROFILE: Product Director relocating to Bengaluru (Net monthly income Rs 5,80,000, zero EMIs, "
        "liquid cash Rs 95,00,000). Seller of PROP-BLR-201 (Crestwood Lakeview Whitefield, asking Rs 3.12 Cr) "
        "demands 45-day closing and has a Rs 2.90 Cr competing cash bid. Assess CMA value, BBMP lake-buffer legal "
        "risk, Bengaluru stamp duty + down payment cash gap, FOIR, and recommended counter-offer."
    ),
}
