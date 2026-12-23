select json_agg(json_build_object('t',to_char(cree_le,'HH24:MI:SS'),'m',modele,'in',entree,'out',sortie,'cr',cache_lu,'cw',cache_ecrit) order by cree_le) from ia_usage;
