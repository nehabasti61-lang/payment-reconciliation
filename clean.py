"""Split payment rows into good rows and rejected rows with a reason."""
import pandas as pd
def clean_payments(df, merchant_ids):
    df = df.copy()
    df["status"] = df["status"].str.strip().str.lower()
    df["reject_reason"] = ""
    df.loc[~df["status"].isin(["succeeded", "failed"]),
           "reject_reason"] = "bad_status"
    df.loc[~df["merchant_id"].isin(merchant_ids),
           "reject_reason"] = "unknown_merchant"
    df.loc[~(df["amount_paise"] > 0), "reject_reason"] = "bad_amount"
    df.loc[~(df["fee_paise"] >= 0), "reject_reason"] = "bad_fee"
    repeat = df["payment_id"].duplicated() & (df["reject_reason"] == "")
    df.loc[repeat, "reject_reason"] = "duplicate_id"
    good = df[df["reject_reason"] == ""].drop(columns="reject_reason")
    rejected = df[df["reject_reason"] != ""]
    return good, rejected
