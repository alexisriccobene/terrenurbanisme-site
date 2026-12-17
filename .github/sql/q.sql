select count(distinct d.insee) couvertes, count(distinct p.insee) avec_prix from terrains_dispo d left join terrains_prix p using (insee)
