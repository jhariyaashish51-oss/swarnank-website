-- Study Material: kharidne se pehle dikhne wala free sample (Syllabus + Unit 1) aur coverage list.
--   preview_path  → sample PDF (private bucket 'study-materials' ke andar). Server 10 minute ka link deta hai.
--   preview_pages → sample ke pages (sirf dikhane ke liye)
--   coverage      → kya-kya shaamil hai (har line ek item; '# ' = samuh, '- ' = bindu)
alter table public.study_materials add column if not exists preview_path text;
alter table public.study_materials add column if not exists preview_pages integer check (preview_pages is null or preview_pages between 1 and 1000);
alter table public.study_materials add column if not exists coverage text;
notify pgrst, 'reload schema';
