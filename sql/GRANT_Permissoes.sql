-- =========================================================
--  Script para conceder permissões ao usuário da API
--  Execute como superuser (postgres) no banco wallet_homolog
-- =========================================================

-- Conectar ao banco correto (se estiver usando psql)
-- \c wallet_homolog

-- Conceder permissões no schema public
GRANT ALL ON SCHEMA public TO wallet_api_homolog;

-- Conceder permissões em TODAS as tabelas existentes
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO wallet_api_homolog;

-- Conceder permissões em TODAS as sequences (para SERIAL/AUTO_INCREMENT)
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO wallet_api_homolog;

-- Garantir que tabelas FUTURAS também tenham permissão (opcional, mas recomendado)
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
GRANT ALL ON TABLES TO wallet_api_homolog;

ALTER DEFAULT PRIVILEGES IN SCHEMA public 
GRANT ALL ON SEQUENCES TO wallet_api_homolog;

-- Verificar permissões (opcional)
-- SELECT grantee, privilege_type 
-- FROM information_schema.role_table_grants 
-- WHERE table_schema='public' AND grantee='wallet_api_homolog';
