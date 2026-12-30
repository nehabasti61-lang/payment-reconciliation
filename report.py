"""Export every reconciliation exception to a CSV file."""
from pathlib import Path
import pandas as pd
from db import get_engine
QUERY = """
SELECT m.merchant_name, r.payout_date, r.result,
       r.expected_paise / 100.0 AS expected_rupees,
       r.actual_paise / 100.0 AS actual_rupees,
       r.diff_paise / 100.0 AS diff_rupees
FROM v_reconciliation r JOIN merchants m USING (merchant_id)
WHERE r.result <> 'MATCHED'
ORDER BY ABS(r.diff_paise) DESC
"""
def main():
    df = pd.read_sql(QUERY, get_engine())
    Path("output").mkdir(exist_ok=True)
    df.to_csv("output/exceptions.csv", index=False)
    print(df["result"].value_counts().to_string())
if __name__ == "__main__":
    main()
