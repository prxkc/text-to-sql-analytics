-- Run this script as a PostgreSQL superuser after schema + seed setup.
-- Replace <READONLY_PASSWORD> before execution.

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'text2sql_readonly') THEN
        CREATE ROLE text2sql_readonly LOGIN PASSWORD '<READONLY_PASSWORD>';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE text2sql TO text2sql_readonly;
GRANT USAGE ON SCHEMA public TO text2sql_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO text2sql_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO text2sql_readonly;
