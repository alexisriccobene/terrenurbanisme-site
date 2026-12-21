create or replace function public.terrains_autour(p_lat float8, p_lon float8, p_km int)
returns table(insee text, nom text, lat float8, lon float8) language sql stable set search_path to 'public' as $$
  select t.insee::text, t.nom::text, t.lat::float8, t.lon::float8 from terrains_communes t
  where t.lat between p_lat - p_km / 111.0 and p_lat + p_km / 111.0
    and t.lon between p_lon - p_km / (111.0 * cos(radians(p_lat))) and p_lon + p_km / (111.0 * cos(radians(p_lat)))
$$;
revoke all on function public.terrains_autour(float8, float8, int) from public, anon, authenticated;
grant execute on function public.terrains_autour(float8, float8, int) to service_role;
select json_build_object('ok', (select count(*) from terrains_autour(47.79, 3.57, 10)));
