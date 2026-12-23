-- Migration 35: second-language choice inside a paper (Varg 3: English OR Sanskrit for Q36-50).
-- Sirf naye columns. Purane papers / attempts par koi asar nahi (khaali = default).
alter table public.test_papers  add column if not exists lang_options jsonb;
alter table public.test_attempts add column if not exists lang_option text;
notify pgrst, 'reload schema';
