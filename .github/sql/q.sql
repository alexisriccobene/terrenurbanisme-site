create or replace view public.terrains_communes with (security_invoker = true) as select insee, max(commune) as nom, avg(lat) as lat, avg(lon) as lon from public.terrains_dispo where statut in ('libre','divisible') group by insee;
revoke all on public.terrains_communes from anon, authenticated;
select count(*)::text as n from public.terrains_communes
