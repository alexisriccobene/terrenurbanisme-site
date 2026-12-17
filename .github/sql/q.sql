update public.terrains_dispo set zone = 'Carte communale' where typezone = 'CC';
create or replace function public.terrains_apercu(p_insee text[], p_smin int, p_smax int, p_types text[])
returns json language sql stable security definer set search_path = public as $$
  with t as (select * from terrains_dispo where insee = any(p_insee) and statut = any(p_types)
             and (p_smin is null or surface >= p_smin) and (p_smax is null or surface <= p_smax))
  select json_build_object(
    'total', (select count(*) from t),
    'communes', coalesce((select json_agg(x) from (select insee, max(commune) nom, count(*) filter (where statut='libre') libres, count(*) filter (where statut='divisible') divisibles from t group by insee) x), '[]'::json),
    'points', coalesce((select json_agg(json_build_array(la, lo)) from (select distinct round(lat::numeric, 2) la, round(lon::numeric, 2) lo from t limit 800) p), '[]'::json),
    'exemples', coalesce((select json_agg(e) from (select commune, surface, surface_libre libre, statut, zone, typezone from t order by md5(idu) limit 6) e), '[]'::json));
$$;
revoke all on function public.terrains_apercu(text[], int, int, text[]) from public, anon, authenticated;
select (public.terrains_apercu(array['2A288','2A114'], 500, null, array['libre','divisible'])->>'total') as n
