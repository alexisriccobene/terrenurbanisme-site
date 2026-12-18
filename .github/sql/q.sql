create table if not exists public.terrains_suivi (
  email text not null, idu text not null,
  visite boolean not null default false, contact boolean not null default false, courrier boolean not null default false,
  offre boolean not null default false, achete boolean not null default false, note text, maj timestamptz not null default now(),
  primary key (email, idu));
alter table public.terrains_suivi enable row level security;
revoke all on public.terrains_suivi from anon, authenticated;
update public.terrains_achats set expire_le = '2099-12-31' where statut = 'paye';
select (select count(*) from terrains_achats where statut='paye') payes, (select count(*) from terrains_suivi) suivi;
