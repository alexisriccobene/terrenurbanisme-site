create table if not exists public.ia_usage (
  id bigserial primary key, cree_le timestamptz default now(), modele text, contexte text,
  entree int default 0, sortie int default 0, cache_lu int default 0, cache_ecrit int default 0, ref text);
alter table public.ia_usage enable row level security;
revoke all on public.ia_usage from anon, authenticated;
select json_build_object('ok', (select count(*) from ia_usage));
