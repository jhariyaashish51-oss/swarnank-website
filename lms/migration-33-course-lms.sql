-- ===========================================
-- Migration 33: Course LMS — subjects, lecture extras, class schedule.
-- Sirf ADD (naye table / columns / trigger). Koi purana data delete ya badla
-- nahi jaata, siwaay naye subject_id column ko maujooda `section` se bharne ke.
-- Saare tables par RLS ON, koi policy nahi: website ka server (service role)
-- hi padhta / likhta hai aur wahi enrollment / free-demo jaanchta hai.
-- ===========================================

create table if not exists public.course_subjects (
  id uuid primary key default gen_random_uuid(),
  course_id uuid not null references public.courses(id) on delete cascade,
  name text not null,
  description text,
  thumbnail_url text,
  order_number integer not null default 0,
  is_enabled boolean not null default true,
  created_at timestamptz not null default now(),
  unique (course_id, name)
);
create index if not exists course_subjects_course_idx on public.course_subjects (course_id, order_number);
alter table public.course_subjects enable row level security;

alter table public.course_videos add column if not exists subject_id uuid references public.course_subjects(id) on delete set null;
alter table public.course_videos add column if not exists description text;
alter table public.course_videos add column if not exists thumbnail_url text;
alter table public.course_videos add column if not exists faculty_name text;
alter table public.course_videos add column if not exists is_published boolean not null default true;
alter table public.course_videos add column if not exists is_free_demo boolean not null default false;
alter table public.course_videos add column if not exists test_paper_id uuid references public.test_papers(id) on delete set null;
alter table public.course_videos add column if not exists pdfs jsonb not null default '[]'::jsonb;
create index if not exists course_videos_subject_idx on public.course_videos (subject_id, order_number);
create index if not exists course_videos_test_idx on public.course_videos (test_paper_id) where test_paper_id is not null;

-- Lecture bina subject ke aaye (teacher ka purana "section" tareeka) to
-- section ke naam se subject dhoondho / banao.
create or replace function public.course_video_subject() returns trigger language plpgsql as $$
declare sid uuid; nm text;
begin
  if new.subject_id is null then
    nm := coalesce(nullif(trim(new.section), ''), 'General');
    select id into sid from public.course_subjects where course_id = new.course_id and name = nm;
    if sid is null then
      insert into public.course_subjects (course_id, name, order_number)
      values (new.course_id, nm, coalesce((select max(order_number) + 1 from public.course_subjects where course_id = new.course_id), 1))
      on conflict (course_id, name) do update set name = excluded.name
      returning id into sid;
    end if;
    new.subject_id := sid;
  end if;
  if new.section is null or trim(new.section) = '' then
    select name into new.section from public.course_subjects where id = new.subject_id;
  end if;
  return new;
end $$;
drop trigger if exists course_video_subject_trg on public.course_videos;
create trigger course_video_subject_trg before insert or update of subject_id, section on public.course_videos
  for each row execute function public.course_video_subject();

-- Maujooda lectures: section → subject (pehli baar).
insert into public.course_subjects (course_id, name, order_number)
select v.course_id, coalesce(nullif(trim(v.section), ''), 'General'), min(v.order_number)
from public.course_videos v
group by v.course_id, coalesce(nullif(trim(v.section), ''), 'General')
on conflict (course_id, name) do nothing;
update public.course_videos v set subject_id = s.id
from public.course_subjects s
where v.subject_id is null and s.course_id = v.course_id and s.name = coalesce(nullif(trim(v.section), ''), 'General');

-- Class schedule (maujooda live_classes ko badhaya).
alter table public.live_classes add column if not exists subject_id uuid references public.course_subjects(id) on delete set null;
alter table public.live_classes add column if not exists topic text;
alter table public.live_classes add column if not exists class_type text not null default 'live';
alter table public.live_classes add column if not exists status text not null default 'scheduled';
alter table public.live_classes add column if not exists location text;
alter table public.live_classes add column if not exists recording_video_id uuid references public.course_videos(id) on delete set null;
alter table public.live_classes add column if not exists updated_at timestamptz not null default now();
do $$ begin
  alter table public.live_classes add constraint live_classes_type_chk check (class_type in ('live','offline','recorded'));
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.live_classes add constraint live_classes_status_chk check (status in ('scheduled','cancelled'));
exception when duplicate_object then null; end $$;
create index if not exists live_classes_course_time_idx on public.live_classes (course_id, starts_at);
alter table public.live_classes enable row level security;

notify pgrst, 'reload schema';
