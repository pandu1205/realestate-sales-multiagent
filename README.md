# PropPulse AI — Real Estate Property Sales Multi-Agent Deal Desk

Built with **LangGraph**, **Streamlit**, and **Groq (`openai/gpt-oss-120b`)**.

## Multi-Agent Architecture
1. **Deal Router & Orchestrator (`deal_orchestrator`)**: Classifies deal complexity and dispatches parallel subtasks.
2. **Parallel 2nd-Level Specialists (`Send`)**:
   - **Property Valuation & CMA Agent** (`search_property_inventory`, `get_comparable_sales_cma`, `inspect_property_specs_and_rera`)
   - **Mortgage, Tax & ROI Agent** (`calculate_mortgage_and_foir`, `estimate_closing_costs_and_taxes`, `project_rental_yield_and_roi`)
   - **Title Risk & Negotiation Agent** (`check_title_and_legal_flags`, `evaluate_seller_flexibility_and_incentives`, `benchmark_competing_offers`)
3. **Deal Strategist (`deal_strategist`)**: Synthesizes an executive Deal Sheet & Negotiation Playbook.
4. **Financial & Legal Compliance Checker (`deal_checker`)**: Audits cash-to-close (down payment + stamp duty/GST vs liquid cash), FOIR <= 50%, and title/RERA contingencies, triggering revisions if needed.

## Run Locally
```bash
uv run streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **Create app** -> **Yup, I have an app**.
3. Select this repository (`pandu1205/realestate-sales-multiagent`), branch `main`, and main file `app.py`.
4. Open **Advanced settings** -> **Secrets** and paste your `GROQ_API_KEY` from `.streamlit/secrets.toml`:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
5. Click **Deploy**.
