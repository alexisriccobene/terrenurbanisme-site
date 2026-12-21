select json_build_object('def',(select pg_get_functiondef('public.terrains_voisines(text,int)'::regprocedure)),
 'ref', (select count(*) from information_schema.tables where table_name in ('communes_ref','communes','villes')),
 'tables',(select json_agg(table_name) from information_schema.tables where table_schema='public' and table_name ilike any(array['%commune%','%ville%'])));
