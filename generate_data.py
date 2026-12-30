"""Create SYNTHETIC payment data, including deliberate errors."""
import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
DATA = Path("data")
def main(n_payments=20000, seed=42):
    random.seed(seed) # same seed = same data every run
    DATA.mkdir(exist_ok=True)
    merchants = [{
        "merchant_id": i,
        "merchant_name": f"Merchant_{i:03d}",
        "category": random.choice(["grocery", "software", "travel", "fashion"]),
        "joined_on": "2025-01-15",
    } for i in range(1, 51)]
    start = datetime(2026, 9, 1)
    payments, refunds, disputes = [], [], []
    for n in range(1, n_payments + 1):
        amount = random.randint(100, 5000) * 100 # paise
        status = "succeeded" if random.random() < 0.93 else "failed"
        when = start + timedelta(seconds=random.randint(0, 90 * 86400 - 1))
        pay = {
            "payment_id": f"pay_{n:06d}",
            "merchant_id": random.randint(1, 50),
            "created_at": when,
            "amount_paise": amount,
            # Simulated flat 2% fee. NOT real Stripe pricing.
            "fee_paise": round(amount * 0.02) if status == "succeeded" else 0,
            "status": status,
        }
        payments.append(pay)
        if status != "succeeded":
            continue
        chance = random.random()
        later = when + timedelta(days=random.randint(1, 5))
        if chance < 0.03:
            refunds.append({"refund_id": f"ref_{n:06d}",
                            "payment_id": pay["payment_id"],
                            "created_at": later, "amount_paise": amount})
        elif chance < 0.035:
            disputes.append({"dispute_id": f"dis_{n:06d}",
                             "payment_id": pay["payment_id"],
                             "opened_at": later, "amount_paise": amount})
    # A few likely double charges: same merchant and amount, 20 s apart.
    for k, p in enumerate([x for x in payments
                           if x["status"] == "succeeded"][:5], 1):
        payments.append({**p, "payment_id": f"pay_double_{k}",
                         "created_at": p["created_at"] + timedelta(seconds=20)})
    # Correct payouts first: the same D+2 rule as the SQL view.
    totals = {}
    def add(merchant_id, when, value):
        key = (merchant_id, (when + timedelta(days=2)).date())
        totals[key] = totals.get(key, 0) + value
    by_id = {p["payment_id"]: p for p in payments}
    for p in payments:
        if p["status"] == "succeeded":
            add(p["merchant_id"], p["created_at"],
                p["amount_paise"] - p["fee_paise"])
    for r in refunds:
        add(by_id[r["payment_id"]]["merchant_id"], r["created_at"],
            -r["amount_paise"])
    for d in disputes:
        add(by_id[d["payment_id"]]["merchant_id"], d["opened_at"],
            -d["amount_paise"])
    payouts = [{"payout_id": f"po_{i:06d}", "merchant_id": m,
                "payout_date": day, "amount_paise": value}
               for i, ((m, day), value) in enumerate(sorted(totals.items()), 1)
               if value > 0]
    # Now break some payouts on purpose.
    bad = random.sample(range(len(payouts)), 45)
    for i in bad[:15]: # short paid
        payouts[i]["amount_paise"] -= 10000
    extra = [{**payouts[i], "payout_id": payouts[i]["payout_id"] + "_dup"}
             for i in bad[15:30]] # paid twice
    missing = set(bad[30:]) # never paid
    payouts = [p for i, p in enumerate(payouts) if i not in missing] + extra
    # Dirty rows for the loader to reject.
    dirty = [dict(p) for p in payments[:20]] # duplicate ids
    for n in range(1, 11): # negative amounts
        dirty.append({**payments[n], "payment_id": f"bad_{n:03d}",
                      "amount_paise": -100})
    frames = {"merchants": merchants, "payments": payments + dirty,
              "refunds": refunds, "disputes": disputes, "payouts": payouts}
    for name, rows in frames.items():
        pd.DataFrame(rows).to_csv(DATA / f"{name}.csv", index=False)
        print(f"{name}: {len(rows)} rows")
if __name__ == "__main__":
    main()
