select statut, zone, surface, round(lat::numeric,5) lat, round(lon::numeric,5) lon from terrains_rows(array['75056']) where statut='libre' order by surface desc limit 8
