create table if not exists public.friches (
  site_id text primary key, site_nom text, site_type text, site_adresse text, comm_insee text, site_statut text,
  bati_type text, bati_surface numeric, unite_fonciere_surface numeric, unite_fonciere_refcad text, urba_zone_type text,
  activite_libelle text, proprio_personne text, site_url text, source_nom text, site_actu_date text, lat float8, lon float8, maj timestamptz default now());
create index if not exists friches_insee on public.friches (comm_insee);
create index if not exists friches_geo on public.friches (lat, lon);
alter table public.friches enable row level security;
revoke all on public.friches from anon, authenticated;
create table if not exists public.bodacc_procedures (
  id text primary key, date_parution date, famille text, nature text, denomination text, siren text, forme_juridique text,
  adresse text, code_postal text, ville text, departement text, tribunal text, url text, maj timestamptz default now());
create index if not exists bodacc_siren on public.bodacc_procedures (siren);
create index if not exists bodacc_cp on public.bodacc_procedures (code_postal);
create index if not exists bodacc_date on public.bodacc_procedures (date_parution);
alter table public.bodacc_procedures enable row level security;
revoke all on public.bodacc_procedures from anon, authenticated;
select 'ok' r;
