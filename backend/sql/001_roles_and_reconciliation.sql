DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'svc_webapp') THEN
        CREATE ROLE svc_webapp LOGIN PASSWORD 'svc_webapp_dev';
    END IF;
END
$$;

REVOKE ALL ON SCHEMA ingestion FROM svc_webapp;
REVOKE ALL ON ALL TABLES IN SCHEMA ingestion FROM svc_webapp;

GRANT USAGE ON SCHEMA ingestion TO svc_webapp;
GRANT SELECT ON ALL TABLES IN SCHEMA ingestion TO svc_webapp;
ALTER DEFAULT PRIVILEGES IN SCHEMA ingestion GRANT SELECT ON TABLES TO svc_webapp;

CREATE SCHEMA IF NOT EXISTS reconciliation;
GRANT ALL PRIVILEGES ON SCHEMA reconciliation TO svc_webapp;

CREATE TABLE IF NOT EXISTS reconciliation.users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'analyst',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA reconciliation TO svc_webapp;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA reconciliation TO svc_webapp;
