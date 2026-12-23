select json_build_object('par_modele',(select json_agg(x) from (select model, count(*) n from analyses_reglement group by model) x),
'aucun_ex',(select json_agg(left(analysis::text,300)) from (select analysis from analyses_reglement where model='aucun' order by created_at desc limit 2) y));
