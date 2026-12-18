alter table public.terrains_achats add column if not exists idus text[];
create or replace function public.terrains_selection(p_insee text[], p_smin int, p_smax int, p_types text[], p_exclure text[], p_n int)
returns text[] language sql stable security definer set search_path = public as $$
  select coalesce(array_agg(idu), '{}') from (
    select d.idu from terrains_dispo d
    where d.insee = any(p_insee) and d.statut = any(p_types)
      and (p_smin is null or d.surface >= p_smin) and (p_smax is null or d.surface <= p_smax)
      and coalesce(d.feu, '') <> 'rouge' and not (d.idu = any(coalesce(p_exclure, '{}')))
    order by case d.feu when 'vert' then 0 when 'orange' then 1 else 2 end,
      abs(d.surface - (coalesce(p_smin, 0) + coalesce(p_smax, coalesce(p_smin, 0) * 2)) / 2.0) / greatest(coalesce(p_smin, 500), 1),
      (d.pm_nom is null), md5(d.idu)
    limit greatest(1, least(p_n, 50))) x;
$$;
create or replace function public.terrains_detail(p_idus text[])
returns json language sql stable security definer set search_path = public as $$
  with px as (
    select c.insee, coalesce(p.prix_m2, (select p2.prix_m2 from terrains_communes c2 join terrains_prix p2 on p2.insee = c2.insee
        where c2.insee <> c.insee and (c2.lat - c.lat)^2 + ((c2.lon - c.lon) * 0.75)^2 < 0.0185 order by (c2.lat - c.lat)^2 + ((c2.lon - c.lon) * 0.75)^2 limit 1)) prix_m2,
      case when p.prix_m2 is not null then 'commune' else 'secteur' end prix_src
    from terrains_communes c left join terrains_prix p on p.insee = c.insee where c.insee in (select distinct left(i, 5) from unnest(p_idus) i))
  select coalesce(json_agg(x order by x.commune, x.surface), '[]'::json) from (
    select d.idu, d.commune, d.section, d.numero, d.surface, d.surface_libre, d.statut, d.zone, d.typezone, d.lat, d.lon, d.pm_nom, d.pm_siren, d.pm_forme, px.prix_m2, px.prix_src,
      d.feu, d.erc, d.esa, d.ppr, d.rivage, d.pente
    from terrains_dispo d left join px on px.insee = d.insee where d.idu = any(p_idus)) x;
$$;
revoke all on function public.terrains_selection(text[], int, int, text[], text[], int) from public, anon, authenticated;
revoke all on function public.terrains_detail(text[]) from public, anon, authenticated;
grant execute on function public.terrains_selection(text[], int, int, text[], text[], int) to service_role;
grant execute on function public.terrains_detail(text[]) to service_role;
select array_length(public.terrains_selection(array['2A288'], 800, 1500, array['libre','divisible'], null, 10),1) n,
 (select json_agg(json_build_object('r',x->>'section'||' '||(x->>'numero'),'s',x->>'surface','f',x->>'feu')) from json_array_elements(public.terrains_detail(public.terrains_selection(array['2A288'], 800, 1500, array['libre','divisible'], null, 10))) x) d
