-- All money is stored in paise (1 rupee = 100 paise) as whole numbers.
DROP VIEW IF EXISTS v_reconciliation;
DROP TABLE IF EXISTS payouts, disputes, refunds, payments, merchants CASCADE;
CREATE TABLE merchants (
    merchant_id INT PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    category TEXT NOT NULL,
    joined_on DATE NOT NULL
);
CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    merchant_id INT NOT NULL REFERENCES merchants(merchant_id),
    created_at TIMESTAMP NOT NULL,
    amount_paise BIGINT NOT NULL CHECK (amount_paise > 0),
    fee_paise BIGINT NOT NULL CHECK (fee_paise >= 0),
    status TEXT NOT NULL CHECK (status IN ('succeeded','failed'))
);
CREATE TABLE refunds (
    refund_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    created_at TIMESTAMP NOT NULL,
    amount_paise BIGINT NOT NULL CHECK (amount_paise > 0)
);
CREATE TABLE disputes (
    dispute_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    opened_at TIMESTAMP NOT NULL,
    amount_paise BIGINT NOT NULL CHECK (amount_paise > 0)
);
-- No UNIQUE on (merchant_id, payout_date): we WANT to catch double payouts.
CREATE TABLE payouts (
    payout_id TEXT PRIMARY KEY,
    merchant_id INT NOT NULL REFERENCES merchants(merchant_id),
    payout_date DATE NOT NULL,
    amount_paise BIGINT NOT NULL
);
CREATE INDEX idx_payments_merchant_date ON payments (merchant_id, created_at);
CREATE INDEX idx_refunds_payment ON refunds (payment_id);
CREATE INDEX idx_disputes_payment ON disputes (payment_id);
