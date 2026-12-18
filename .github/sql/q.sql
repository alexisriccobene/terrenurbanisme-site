select insee, nom, n_libre, n_div, n_libre+n_div n from terrains_blob where insee like '2A%' or insee like '2B%' order by n desc limit 25;
