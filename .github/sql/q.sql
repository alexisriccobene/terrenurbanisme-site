select statut, count(*) from terrains_dispo group by 1 union all select 'H839:'||statut, surface_libre from terrains_dispo where insee='2A288' and section='H' and numero='839'
