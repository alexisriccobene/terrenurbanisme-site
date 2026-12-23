update analyses_reglement set model = 'obsolete', analysis = analysis || '{"version_remplacee": true, "at": 9000000000000}'::jsonb
where model = 'aucun' and (doc_key = 'PLU/REGLEMENTS/56121_reglement_20260715.pdf' or doc_key like 'DU_200058014/2e018aad7e25effb980f4d34d2d7829c/%') returning doc_key, zone;
