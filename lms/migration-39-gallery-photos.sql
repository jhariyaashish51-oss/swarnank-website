create table if not exists public.gallery_photos (
  id uuid primary key default gen_random_uuid(),
  image_url text not null,
  caption text,
  category text,
  sort_order integer not null default 0,
  is_active boolean not null default true,
  created_at timestamptz not null default now()
);
create index if not exists gallery_photos_active_idx on public.gallery_photos (is_active, sort_order desc, created_at desc);
alter table public.gallery_photos enable row level security;
