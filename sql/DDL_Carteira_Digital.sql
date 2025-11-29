-- =========================================================
--  Script de criação da base, usuário (PostgreSQL)
-- =========================================================

-- Note: In Postgres, you typically run this as a superuser (postgres).
-- 'CREATE DATABASE' cannot run inside a transaction block.

-- 1) Create User
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'wallet_api_homolog') THEN

      CREATE ROLE wallet_api_homolog LOGIN PASSWORD 'api123';
   END IF;
END
$do$;

-- 2) Create Database (This must be run separately if not exists, 
--    but 'IF NOT EXISTS' is not standard SQL for CREATE DATABASE in all versions.
--    We will handle DB creation in the python script or assume it exists.)
--    For the script, we just show the intention.
-- CREATE DATABASE wallet_homolog OWNER wallet_api_homolog;

-- 3) Grants
GRANT ALL PRIVILEGES ON DATABASE wallet_homolog TO wallet_api_homolog;

-- Connect to the database to grant schema privileges
-- \c wallet_homolog

-- GRANT ALL ON SCHEMA public TO wallet_api_homolog;
