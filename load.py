"""Build the tables, clean the CSV files and load them."""
import logging
from pathlib import Path
import pandas as pd
from clean import clean_payments
from db import get_engine
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
def run_sql_file(engine, path):
    with engine.begin() as conn: # commits if no error happens
        conn.exec_driver_sql(Path(path).read_text(encoding="utf-8"))
def main():
    engine = get_engine()
    run_sql_file(engine, "sql/01_schema.sql")
    merchants = pd.read_csv("data/merchants.csv")
    payments, rejected = clean_payments(
        pd.read_csv("data/payments.csv"), merchants["merchant_id"])
    Path("output").mkdir(exist_ok=True)
    rejected.to_csv("output/rejected_payments.csv", index=False)
    logging.info("Rejected %s payment rows", len(rejected))
    tables = {"merchants": merchants, "payments": payments}
    for name in ["refunds", "disputes", "payouts"]:
        tables[name] = pd.read_csv(f"data/{name}.csv")
    for name, frame in tables.items(): # parents are loaded first
        frame.to_sql(name, engine, if_exists="append", index=False,
                     chunksize=5000, method="multi")
        logging.info("Loaded %s rows into %s", len(frame), name)
    run_sql_file(engine, "sql/02_reconciliation_view.sql")
if __name__ == "__main__":
    main()
