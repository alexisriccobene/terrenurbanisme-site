create or replace function public.terrains_liste(p_insee text[], p_smin int, p_smax int, p_types text[])
returns json language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(x order by x.commune, x.surface desc), '[]'::json) from (
    select idu, commune, section, numero, surface, surface_libre, statut, zone, typezone, lat, lon, pm_nom, pm_siren, pm_forme
    from terrains_dispo where insee = any(p_insee) and statut = any(p_types)
      and (p_smin is null or surface >= p_smin) and (p_smax is null or surface <= p_smax)
    limit 5000) x;
$$;
revoke all on function public.terrains_liste(text[], int, int, text[]) from public, anon, authenticated;
grant execute on function public.terrains_liste(text[], int, int, text[]) to service_role;
select json_array_length(public.terrains_liste(array['2A288'], 500, null, array['libre','divisible'])) as n
