select substr(insee,1,2)||' '||statut k, count(distinct insee)::text v, count(*)::text d from terrains_dispo group by 1 order by 1
