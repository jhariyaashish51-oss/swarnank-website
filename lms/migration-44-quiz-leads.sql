-- Migration 44 — Free Mini Test sign-ups (public form at the end of /free-mini-test quizzes)
-- Holds a name and phone number, so NO public policy is created: only the server
-- (service role) can read or write it. The admin panel lists it at /quiz-leads.
create table if not exists public.quiz_leads (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  phone text not null,
  source_set integer,
  score integer,
  consent boolean not null default true,
  status text not null default 'new' check (status in ('new','contacted','joined','not_interested')),
  created_at timestamptz not null default now()
);
create unique index if not exists quiz_leads_phone_uq on public.quiz_leads (phone);
create index if not exists quiz_leads_created_idx on public.quiz_leads (created_at desc);
alter table public.quiz_leads enable row level security;
