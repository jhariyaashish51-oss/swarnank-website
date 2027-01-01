-- Migration 43 — GK one-liners (public section: /gk-one-liners)
-- One row = one question + its answer, in Hindi and English, belonging to a numbered set.
create table if not exists public.gk_oneliners (
  id uuid primary key default gen_random_uuid(),
  set_no integer not null check (set_no between 1 and 200),
  sort_order integer not null default 0,
  subject text not null,
  subject_hi text,
  q_hi text not null,
  a_hi text not null,
  q_en text not null,
  a_en text not null,
  is_published boolean not null default true,
  created_at timestamptz not null default now()
);
create unique index if not exists gk_oneliners_set_order_uq on public.gk_oneliners (set_no, sort_order);
alter table public.gk_oneliners enable row level security;
drop policy if exists "gk_oneliners_public_read" on public.gk_oneliners;
create policy "gk_oneliners_public_read" on public.gk_oneliners for select using (is_published = true);
