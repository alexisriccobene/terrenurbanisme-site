alter table public.terrains_dispo add column if not exists erc boolean, add column if not exists esa boolean, add column if not exists ppr boolean, add column if not exists rivage boolean, add column if not exists pente int, add column if not exists feu text;
create or replace function public.terrains_liste(p_insee text[], p_smin int, p_smax int, p_types text[])
returns json language sql stable security definer set search_path = public as $$
  with px as (
    select c.insee, coalesce(p.prix_m2, (select p2.prix_m2 from terrains_communes c2 join terrains_prix p2 on p2.insee = c2.insee
        where c2.insee <> c.insee and (c2.lat - c.lat)^2 + ((c2.lon - c.lon) * 0.75)^2 < 0.0185 order by (c2.lat - c.lat)^2 + ((c2.lon - c.lon) * 0.75)^2 limit 1)) prix_m2,
      case when p.prix_m2 is not null then 'commune' else 'secteur' end prix_src
    from terrains_communes c left join terrains_prix p on p.insee = c.insee where c.insee = any(p_insee))
  select coalesce(json_agg(x order by x.commune, x.surface desc), '[]'::json) from (
    select d.idu, d.commune, d.section, d.numero, d.surface, d.surface_libre, d.statut, d.zone, d.typezone, d.lat, d.lon, d.pm_nom, d.pm_siren, d.pm_forme, px.prix_m2, px.prix_src,
      d.feu, d.erc, d.esa, d.ppr, d.rivage, d.pente
    from terrains_dispo d left join px on px.insee = d.insee where d.insee = any(p_insee) and d.statut = any(p_types)
      and (p_smin is null or d.surface >= p_smin) and (p_smax is null or d.surface <= p_smax)
    limit 5000) x;
$$;
revoke all on function public.terrains_liste(text[], int, int, text[]) from public, anon, authenticated;
grant execute on function public.terrains_liste(text[], int, int, text[]) to service_role;
select count(*) filter (where feu is not null) faits, count(*) total from terrains_dispo
