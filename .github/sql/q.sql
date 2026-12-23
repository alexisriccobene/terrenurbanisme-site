select json_agg(json_build_object('k',doc_key,'z',zone,'a',analysis,'c',created_at::date)) from analyses_reglement where model='aucun';
