-- Daily current affairs: "exam focus + concept" note shown under each item.
alter table public.daily_current_affairs
  add column if not exists exam_note text,
  add column if not exists exam_note_hi text;
