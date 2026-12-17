select insee, commune, count(*) n, round(avg(lat)::numeric,4) lat, round(avg(lon)::numeric,4) lon from terrains_dispo where statut in ('libre','divisible') group by 1,2 order by n desc limit 8
