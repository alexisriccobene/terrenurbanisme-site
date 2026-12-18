select string_agg(distinct insee, ' ' order by insee) l from terrains_dispo where statut in ('libre','divisible','bati','public')
