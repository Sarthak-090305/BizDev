-- Run this once in Supabase Studio -> SQL Editor -> New query -> Run.
create table if not exists leads (
  id uuid primary key default gen_random_uuid(),
  goal text not null,
  company_name text not null,
  source_url text,
  research_summary text,
  tech_signals text[] default '{}',
  score int,
  score_reasoning text,
  email_draft text,
  status text not null default 'discovered',
  created_at timestamptz not null default now()
);

create index if not exists leads_created_at_idx on leads (created_at desc);
