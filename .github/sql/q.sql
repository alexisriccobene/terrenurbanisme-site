select json_build_object('villes_cols',(select json_agg(column_name) from information_schema.columns where table_name='villes'),'n',(select count(*) from villes));
