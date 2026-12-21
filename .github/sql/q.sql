select json_build_object(
 'cols_tc',(select json_agg(column_name) from information_schema.columns where table_name='terrains_communes'),
 'cols_tp',(select json_agg(column_name) from information_schema.columns where table_name='terrains_passes'),
 'communes_avec_terrains',(select count(*) from terrains_communes));
