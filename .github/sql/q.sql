alter table public.terrains_achats alter column user_id drop not null;
alter table public.terrains_achats add column if not exists cle text, add column if not exists credit_user uuid;
create index if not exists terrains_achats_cle on public.terrains_achats (cle);
select count(*) from terrains_achats
