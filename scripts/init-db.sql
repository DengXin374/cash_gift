-- Database initialization script for Cash Gift AI
-- This script runs automatically when PostgreSQL container starts for the first time

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create database if not exists (handled by POSTGRES_DB env var)
-- Database: cash_gift_ai

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE cash_gift_ai TO postgres;

-- Create schema
CREATE SCHEMA IF NOT EXISTS public;

-- Set search path
SET search_path TO public;

-- Note: Tables will be created by Alembic migrations
-- This script only handles database-level initialization

-- Create a health check function
CREATE OR REPLACE FUNCTION public.health_check()
RETURNS TABLE(status text, timestamp timestamptz) AS $$
BEGIN
    RETURN QUERY SELECT 'healthy'::text, now();
END;
$$ LANGUAGE plpgsql;

-- Log initialization
DO $$
BEGIN
    RAISE NOTICE 'Database initialization completed at %', now();
END $$;
