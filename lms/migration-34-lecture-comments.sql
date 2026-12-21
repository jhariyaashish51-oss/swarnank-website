-- Migration 34: lecture comments (doubts / discussion under each lecture).
-- Sirf naya table. RLS ON, koi policy nahi: website ka server hi padhta/likhta hai.
create table if not exists public.lecture_comments (
  id uuid primary key default gen_random_uuid(),
  video_id uuid not null references public.course_videos(id) on delete cascade,
  user_id uuid not null,
  user_name text not null default 'Student',
  is_staff boolean not null default false,
  parent_id uuid references public.lecture_comments(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 1000),
  is_hidden boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists lecture_comments_video_idx on public.lecture_comments (video_id, created_at desc);
alter table public.lecture_comments enable row level security;
notify pgrst, 'reload schema';
