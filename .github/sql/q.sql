select json_build_object('cols',(select json_agg(column_name) from information_schema.columns where table_name='terrains_blob'));
