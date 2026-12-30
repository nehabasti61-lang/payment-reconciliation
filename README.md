# Payment Reconciliation
Synthetic data only; not Stripe data or rules.

Setup: create a .venv, `pip install -r requirements.txt`, copy `.env.example` to `.env`. Then:

    python src/generate_data.py
    python src/load.py
    python src/report.py
    pytest -q
    streamlit run app/dashboard.py
