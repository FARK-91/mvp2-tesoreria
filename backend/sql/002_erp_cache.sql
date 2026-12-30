CREATE TABLE IF NOT EXISTS reconciliation.erp_fiscal_documents (
    id BIGSERIAL PRIMARY KEY,
    erp_id VARCHAR(128) NOT NULL UNIQUE,
    document_type VARCHAR(20) NOT NULL CHECK (document_type IN ('invoice', 'credit_note', 'debit_note')),
    number VARCHAR(128) NOT NULL,
    partner_name VARCHAR(255) NOT NULL,
    issue_date DATE NOT NULL,
    total_amount NUMERIC(18, 2) NOT NULL,
    residual_amount NUMERIC(18, 2) NOT NULL,
    currency CHAR(3) NOT NULL,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reconciliation.erp_payments (
    id BIGSERIAL PRIMARY KEY,
    erp_id VARCHAR(128) NOT NULL UNIQUE,
    payment_date DATE NOT NULL,
    reference VARCHAR(128) NOT NULL,
    partner_name VARCHAR(255) NOT NULL,
    journal_name VARCHAR(128) NOT NULL,
    amount NUMERIC(18, 2) NOT NULL,
    currency CHAR(3) NOT NULL,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

GRANT SELECT, INSERT, UPDATE ON reconciliation.erp_fiscal_documents TO svc_webapp;
GRANT SELECT, INSERT, UPDATE ON reconciliation.erp_payments TO svc_webapp;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA reconciliation TO svc_webapp;
