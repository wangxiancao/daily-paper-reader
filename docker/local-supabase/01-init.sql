-- ============================================================
-- 本地 Supabase 初始化：角色、权限、扩展
-- ============================================================

-- pgvector 扩展
CREATE EXTENSION IF NOT EXISTS vector;

-- Supabase 兼容角色
CREATE ROLE anon LOGIN PASSWORD 'dpr_local_anon' NOINHERIT;
CREATE ROLE authenticated LOGIN PASSWORD 'dpr_local_auth' NOINHERIT;
CREATE ROLE service_role LOGIN PASSWORD 'dpr_local_service' NOINHERIT BYPASSRLS;

-- PostgREST 需要的 schema 权限
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO service_role;

-- anon 默认只能读（后续 RLS 策略控制）
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO anon;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO service_role;

-- pgvector 权限
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;

-- 同步状态表（sync.py 需要）
CREATE TABLE IF NOT EXISTS arxiv_sync_status (
  id text primary key,
  status text,
  updated_at timestamptz default now(),
  embedding_updated_at timestamptz,
  error text
);
GRANT ALL ON arxiv_sync_status TO service_role;
GRANT SELECT ON arxiv_sync_status TO anon;

