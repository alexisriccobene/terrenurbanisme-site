select json_build_object(
 'comptes_cols',(select json_agg(column_name) from information_schema.columns where table_name='comptes'),
 'mvt_cols',(select json_agg(column_name) from information_schema.columns where table_name='mouvements_credits'),
 'comptes_n',(select count(*) from comptes),
 'pros_n',(select count(*) from pros),
 'agents_n',(select count(*) from pro_agents),
 'ventes',(select json_build_object('n',count(*),'ca',sum(montant)) from ventes_origine)
);
