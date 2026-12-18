select count(*) communes, sum(n_libre+n_div) terrains, pg_size_pretty(pg_database_size(current_database())) taille from terrains_blob;
