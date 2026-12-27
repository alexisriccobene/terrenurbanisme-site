select json_build_object(
 'friches', (select json_agg(t) from (select left(comm_insee,2) dep, site_statut, count(*) n, round(sum(coalesce(unite_fonciere_surface,0))/10000) ha from public.friches where comm_insee like '2A%' or comm_insee like '2B%' group by 1,2 order by 1,3 desc) t),
 'friches_france', (select json_build_object('n',count(*),'ha',round(sum(coalesce(unite_fonciere_surface,0))/10000)) from public.friches),
 'bodacc', (select json_agg(t) from (select departement, nature, count(*) n from public.bodacc_procedures where (code_postal like '20%') and date_parution >= date '2025-12-27' group by 1,2 order by 1,3 desc) t),
 'bodacc_dates', (select json_build_object('min',min(date_parution),'max',max(date_parution),'n',count(*)) from public.bodacc_procedures where code_postal like '20%')
) r;
