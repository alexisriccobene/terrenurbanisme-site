select json_build_object('rows',(select json_agg(json_build_object('t',to_char(cree_le,'HH24:MI:SS'),'m',modele,'in',entree,'out',sortie,'cr',cache_lu,'cw',cache_ecrit) order by cree_le) from ia_usage),
 'cache_recent',(select json_agg(json_build_object('k',right(doc_key,50),'z',zone,'m',model)) from analyses_reglement where created_at > now()-interval '1 hour'));
