select json_build_object(
 'statuts', (select json_object_agg(coalesce(status,'?'), n) from (select status, count(*) n from dossiers group by 1) x),
 'dossiers_30j', (select count(*) from dossiers where created_at > now()-interval '30 days'),
 'echecs_30j', (select count(*) from dossiers where created_at > now()-interval '30 days' and status not in ('ready','pending')),
 'duree_med_s', (select percentile_cont(0.5) within group (order by extract(epoch from updated_at-created_at)) from dossiers where status='ready' and created_at > now()-interval '30 days'),
 'duree_p95_s', (select percentile_cont(0.95) within group (order by extract(epoch from updated_at-created_at)) from dossiers where status='ready' and created_at > now()-interval '30 days'),
 'erreurs', (select json_agg(e) from (select left(error,80) e, count(*) from dossiers where error is not null and created_at > now()-interval '30 days' group by 1 order by 2 desc limit 6) y),
 'tables', (select json_agg(table_name order by table_name) from information_schema.tables where table_schema='public' and (table_name ilike '%abonn%' or table_name ilike '%credit%' or table_name ilike '%subscr%' or table_name ilike '%comptes%' or table_name ilike '%pro%'))
);
