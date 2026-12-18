create table if not exists public.terrains_blob (insee text primary key, nom text, lat double precision, lon double precision, n_libre int, n_div int, data text, maj date default current_date);
alter table public.terrains_blob enable row level security;
revoke all on public.terrains_blob from anon, authenticated;
insert into public.terrains_blob (insee, nom, lat, lon, n_libre, n_div, data)
select insee, max(commune), avg(lat), avg(lon), count(*) filter (where statut='libre'), count(*) filter (where statut='divisible'),
  json_agg(json_build_array(idu, surface, surface_libre, case statut when 'libre' then 'l' else 'd' end, zone, round(lat::numeric,6), round(lon::numeric,6), pm_nom, pm_siren,
    case feu when 'vert' then 'v' when 'orange' then 'o' when 'rouge' then 'r' end,
    (case when erc then 1 else 0 end) + (case when esa then 2 else 0 end) + (case when ppr then 4 else 0 end) + (case when rivage then 8 else 0 end), pente))::text
from terrains_dispo where statut in ('libre','divisible') group by insee
on conflict (insee) do update set nom=excluded.nom, lat=excluded.lat, lon=excluded.lon, n_libre=excluded.n_libre, n_div=excluded.n_div, data=excluded.data;
create or replace function public.terrains_rows(p_insee text[])
returns table (idu text, insee text, commune text, section text, numero text, surface int, surface_libre int, statut text, zone text, typezone text, lat double precision, lon double precision,
  pm_nom text, pm_siren text, pm_forme text, feu text, erc boolean, esa boolean, ppr boolean, rivage boolean, pente int)
language sql stable security definer set search_path = public as $$
  select e->>0, b.insee, b.nom, coalesce(nullif(ltrim(substr(e->>0, 9, 2), '0'), ''), '0'), ltrim(substr(e->>0, 11, 4), '0'), (e->>1)::int, (e->>2)::int,
    case e->>3 when 'l' then 'libre' else 'divisible' end, e->>4, null::text, (e->>5)::float8, (e->>6)::float8, e->>7, e->>8, null::text,
    case e->>9 when 'v' then 'vert' when 'o' then 'orange' when 'r' then 'rouge' end,
    coalesce((e->>10)::int, 0) & 1 > 0, coalesce((e->>10)::int, 0) & 2 > 0, coalesce((e->>10)::int, 0) & 4 > 0, coalesce((e->>10)::int, 0) & 8 > 0, (e->>11)::int
  from terrains_blob b, json_array_elements(b.data::json) e where b.insee = any(p_insee);
$$;
revoke all on function public.terrains_rows(text[]) from public, anon, authenticated;
grant execute on function public.terrains_rows(text[]) to service_role;
select (select count(*) from terrains_blob) blobs, (select count(*) from terrains_rows(array['2A288'])) sotta, (select count(*) from terrains_dispo where insee='2A288' and statut in ('libre','divisible')) sotta_avant,
 pg_size_pretty(pg_total_relation_size('terrains_blob')) taille
