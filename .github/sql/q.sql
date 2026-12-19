create or replace function public.terrains_voisines(p_insee text, p_km int)
returns table(insee text, nom text, lat double precision, lon double precision)
language sql stable set search_path = public as $$
  with c as (select t.lat::float8 lat, t.lon::float8 lon from terrains_communes t where t.insee = p_insee limit 1)
  select t.insee::text, t.nom::text, t.lat::float8, t.lon::float8
  from terrains_communes t, c
  where t.lat between c.lat - p_km / 111.0 and c.lat + p_km / 111.0
    and t.lon between c.lon - p_km / (111.0 * cos(radians(c.lat))) and c.lon + p_km / (111.0 * cos(radians(c.lat))) $$;
revoke all on function public.terrains_voisines(text, int) from public, anon, authenticated;
grant execute on function public.terrains_voisines(text, int) to service_role;
select count(*) n, bool_or(insee='33449') ok from terrains_voisines('33449', 25);
