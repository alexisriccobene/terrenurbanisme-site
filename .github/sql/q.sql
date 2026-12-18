select (select string_agg(column_name||':'||data_type, ', ') from information_schema.columns where table_name='zonage_local') cols,
 (select count(*) from zonage_local) n, (select count(distinct insee) from zonage_local) communes,
 (select count(*) from zonage_local where insee='2B096') corte
