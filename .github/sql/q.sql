create table if not exists public.terrains_achats (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null, email text, offre text not null, montant int not null,
  insee text not null, communes text[] not null, rayon int, smin int, smax int, type text,
  session_id text unique, statut text not null default 'attente', paye_le timestamptz, expire_le timestamptz, credit_donne boolean default false,
  cree_le timestamptz default now());
alter table public.terrains_achats enable row level security;
revoke all on public.terrains_achats from anon, authenticated;
select count(*) from public.terrains_achats
