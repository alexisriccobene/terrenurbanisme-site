select json_agg(x) from (select coalesce(nullif(utm,''),referent,'?') src, origine, count(*) n, sum(montant) ca from ventes_origine group by 1,2 order by 3 desc) x;
