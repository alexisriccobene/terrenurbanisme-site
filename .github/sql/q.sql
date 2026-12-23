select json_build_object('cols',(select json_agg(column_name) from information_schema.columns where table_name='analyses_reglement'),
 'ex',(select json_agg(x) from (select * from analyses_reglement order by random() limit 2) x));
