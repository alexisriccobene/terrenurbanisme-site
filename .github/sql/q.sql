select insee, nom, n_libre+n_div t from terrains_blob where insee like '6938%' or insee like '751%' or insee like '132%' or insee in ('2A288','2B033') order by 1
