select json_build_object(
 'compte',(select row_to_json(c) from (select c.* from comptes c join auth.users u on u.id=c.user_id where lower(u.email)='contact@terrenurbanisme.com') c),
 'cols',(select json_agg(column_name) from information_schema.columns where table_schema='public' and table_name='comptes'),
 'agents',(select count(*) from pro_agents p join auth.users u on u.id=p.user_id where lower(u.email)='contact@terrenurbanisme.com'));
