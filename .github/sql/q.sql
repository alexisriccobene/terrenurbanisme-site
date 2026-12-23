select json_build_object('reste',(select count(*) from analyses_reglement where model='aucun'),
'nouveaux',(select json_agg(json_build_object('z',zone,'zt',analysis->'zone_trouvee','car',left(analysis->>'caractere',140),'emp',analysis->'chiffres'->'emprise_sol_max_pct','h',analysis->'chiffres'->'hauteur_facade_max_m')) from analyses_reglement where created_at > now() - interval '15 minutes'));
