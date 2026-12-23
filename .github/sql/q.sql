update analyses_reglement set model = 'absent', analysis = analysis || '{"absent_du_fichier": true, "at": 9000000000000}'::jsonb
where doc_key like 'reglements/DU_200093201/%' and model = 'aucun' and zone in ('UOP3|v2','UCM1.1.1|v2','UCH|v2','UCM2.1.1|v2') returning zone;
