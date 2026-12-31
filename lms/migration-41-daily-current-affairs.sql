-- Migration 41 — Daily Current Affairs (public section: /current-affairs)
-- One row = one news item of one day, tagged with the exams it matters for.
create table if not exists public.daily_current_affairs (
  id uuid primary key default gen_random_uuid(),
  ca_date date not null,
  scope text not null default 'national' check (scope in ('national','mp','international')),
  category text not null default 'National',
  title text not null,
  title_hi text,
  summary text not null,
  summary_hi text,
  -- upsc, mppsc, ssc, railway, banking, mpesb
  exams text[] not null default '{}',
  source text,
  is_published boolean not null default true,
  sort_order integer not null default 0,
  created_at timestamptz not null default now()
);
create unique index if not exists daily_ca_date_title_uq on public.daily_current_affairs (ca_date, title);
create index if not exists daily_ca_date_idx on public.daily_current_affairs (ca_date desc, sort_order);
alter table public.daily_current_affairs enable row level security;
drop policy if exists "daily_ca_public_read" on public.daily_current_affairs;
create policy "daily_ca_public_read" on public.daily_current_affairs for select using (is_published = true);
