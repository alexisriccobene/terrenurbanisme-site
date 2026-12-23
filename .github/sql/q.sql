select json_build_object(
 'comptes_cols',(select json_agg(column_name) from information_schema.columns where table_name='comptes'),
 'comptes_n',(select count(*) from comptes),
 'mvt_types',(select json_object_agg(coalesce(t,'?'),n) from (select coalesce(motif, type::text) t, count(*) n from mouvements_credits group by 1) a),
 'pros_cols',(select json_agg(column_name) from information_schema.columns where table_name='pros'),
 'pros_n',(select count(*) from pros),
 'agents_n',(select count(*) from pro_agents),
 'abonnes',(select count(*) from comptes where to_jsonb(comptes)::text ilike '%sub_%'),
 'ventes',(select json_build_object('n',count(*),'ca',sum(montant)) from ventes_origine)
);
