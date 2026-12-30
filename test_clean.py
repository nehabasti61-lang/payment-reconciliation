import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from clean import clean_payments # noqa: E402
def row(pid="p1", merchant=1, amount=100, status="succeeded"):
    return {"payment_id": pid, "merchant_id": merchant,
            "amount_paise": amount, "fee_paise": 2, "status": status}
def test_good_row_passes():
    good, bad = clean_payments(pd.DataFrame([row()]), [1])
    assert len(good) == 1 and len(bad) == 0
def test_bad_rows_are_rejected_with_reason():
    df = pd.DataFrame([row(), row(), row("p2", amount=-5), row("p3", merchant=9)])
    good, bad = clean_payments(df, [1])
    assert len(good) == 1
    assert list(bad["reject_reason"]) == [
        "duplicate_id", "bad_amount", "unknown_merchant"]
def test_empty_file():
    df = pd.DataFrame([row()]).iloc[0:0]
    good, bad = clean_payments(df, [1])
    assert good.empty and bad.empty
