-- Migration 37: series students ke liye limited-time add-on offer
alter table public.test_series_materials add column if not exists addon_until timestamptz;
