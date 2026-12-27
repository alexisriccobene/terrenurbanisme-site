select json_build_object('abonnes',(select json_agg(t) from (select formule, count(*) n from public.comptes where formule is not null or pro group by 1) t)) r;
