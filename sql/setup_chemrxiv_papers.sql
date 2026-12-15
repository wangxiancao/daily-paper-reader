-- ============================================================
-- ChemRxiv 预印本源：个人 Supabase 一键初始化脚本
-- ============================================================
-- 用途：
-- - 在你自己的 Supabase 项目中创建 public.chemrxiv_papers 表；
-- - 创建 exact 向量召回与 BM25 全文召回 RPC；
-- - 开启 RLS 并授予 anon / authenticated 只读权限（供前端与日常流水线读取）。
--
-- 使用方式：
-- 1. 打开 Supabase Dashboard → SQL Editor → New query；
-- 2. 粘贴本文件全部内容并点击 Run（可重复执行，幂等）。
-- ============================================================

begin;

create extension if not exists vector;

create table if not exists public.chemrxiv_papers (
  id text primary key,
  source text not null default 'chemrxiv',
  source_paper_id text,
  doi text,
  version text,
  title text not null,
  abstract text,
  authors jsonb not null default '[]'::jsonb,
  primary_category text,
  categories jsonb not null default '[]'::jsonb,
  published timestamptz,
  link text,
  pdf_url text,
  embedding vector(384),
  embedding_model text,
  embedding_dim int,
  embedding_updated_at timestamptz,
  updated_at timestamptz not null default now()
);

create index if not exists chemrxiv_papers_source_published_idx
  on public.chemrxiv_papers (source, published desc);

create index if not exists chemrxiv_papers_published_idx
  on public.chemrxiv_papers (published desc);

create index if not exists chemrxiv_papers_doi_idx
  on public.chemrxiv_papers (doi);

create index if not exists chemrxiv_papers_title_abstract_fts_idx
  on public.chemrxiv_papers
  using gin (to_tsvector('english', coalesce(title, '') || ' ' || coalesce(abstract, '')));

-- Supabase 官方推荐：建表时同步创建 HNSW 余弦向量索引，避免数据量增长后退化为全表扫描
create index if not exists chemrxiv_papers_embedding_hnsw_idx
  on public.chemrxiv_papers
  using hnsw (embedding vector_cosine_ops);

-- ------------------------------------------------------------
-- 精确余弦向量召回 RPC
-- ------------------------------------------------------------
create or replace function public.match_chemrxiv_papers_exact(
  query_embedding vector,
  match_count int,
  filter_published_start timestamptz default null,
  filter_published_end timestamptz default null
)
returns table (
  id text,
  title text,
  abstract text,
  authors jsonb,
  primary_category text,
  categories jsonb,
  published timestamptz,
  link text,
  pdf_url text,
  doi text,
  source text,
  similarity float8
)
language sql stable
set search_path = public, pg_temp
as $$
  select
    p.id,
    p.title,
    p.abstract,
    p.authors,
    p.primary_category,
    p.categories,
    p.published,
    p.link,
    p.pdf_url,
    p.doi,
    p.source,
    1 - (p.embedding <=> query_embedding) as similarity
  from public.chemrxiv_papers p
  where p.embedding is not null
    and (filter_published_start is null or p.published >= filter_published_start)
    and (filter_published_end is null or p.published < filter_published_end)
  order by p.embedding <=> query_embedding
  limit match_count;
$$;

-- ------------------------------------------------------------
-- BM25 / PostgreSQL FTS 全文召回 RPC
-- ------------------------------------------------------------
create or replace function public.match_chemrxiv_papers_bm25(
  query_text text,
  match_count int,
  filter_published_start timestamptz default null,
  filter_published_end timestamptz default null
)
returns table (
  id text,
  title text,
  abstract text,
  authors jsonb,
  primary_category text,
  categories jsonb,
  published timestamptz,
  link text,
  pdf_url text,
  doi text,
  source text,
  similarity float8,
  score float8
)
language sql stable
set search_path = public, pg_temp
as $$
  select
    p.id,
    p.title,
    p.abstract,
    p.authors,
    p.primary_category,
    p.categories,
    p.published,
    p.link,
    p.pdf_url,
    p.doi,
    p.source,
    0::float8 as similarity,
    ts_rank_cd(
      to_tsvector('english', coalesce(p.title, '') || ' ' || coalesce(p.abstract, '')),
      plainto_tsquery('english', query_text)
    ) as score
  from public.chemrxiv_papers p
  where to_tsvector('english', coalesce(p.title, '') || ' ' || coalesce(p.abstract, ''))
        @@ plainto_tsquery('english', query_text)
    and (filter_published_start is null or p.published >= filter_published_start)
    and (filter_published_end is null or p.published < filter_published_end)
  order by score desc
  limit match_count;
$$;

-- ------------------------------------------------------------
-- 只读权限与 RLS 策略（写入/更新/删除仍仅限 service key）
-- ------------------------------------------------------------
grant usage on schema public to anon, authenticated;

alter table public.chemrxiv_papers enable row level security;

-- 最小权限原则：显式回收旧项目默认授予 anon / authenticated 的写权限，仅保留只读
revoke insert, update, delete, truncate, references, trigger
  on public.chemrxiv_papers from anon, authenticated;

grant select on table public.chemrxiv_papers to anon, authenticated;

drop policy if exists "public read chemrxiv papers" on public.chemrxiv_papers;
create policy "public read chemrxiv papers"
on public.chemrxiv_papers
for select
to anon, authenticated
using (
  true
);

grant execute on function public.match_chemrxiv_papers_exact(vector, int, timestamptz, timestamptz)
to anon, authenticated;
grant execute on function public.match_chemrxiv_papers_bm25(text, int, timestamptz, timestamptz)
to anon, authenticated;

commit;
