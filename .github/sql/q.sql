select commune, statut, count(*) n, count(feu) avec_feu from terrains_dispo where insee in ('2B096','2B123','2B148','2B251') group by 1,2 order by 1,2
