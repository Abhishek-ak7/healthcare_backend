-- postgres-init.sql
-- Initialize database with additional configurations

-- Create additional roles if needed
-- CREATE ROLE healthcare_user WITH LOGIN PASSWORD 'healthcare_password';

-- Grant privileges
-- GRANT ALL PRIVILEGES ON DATABASE healthcare_db TO healthcare_user;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Set timezone
SET TIMEZONE = 'UTC';