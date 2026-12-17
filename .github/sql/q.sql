select p.insee, d.commune, p.prix_m2, p.n from terrains_prix p join (select distinct insee, commune from terrains_dispo) d using (insee) order by p.n desc limit 12
