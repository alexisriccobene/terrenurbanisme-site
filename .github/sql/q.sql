select count(*) blobs, (select count(*) from terrains_passes) passes, sum(n_libre+n_div) terr, pg_size_pretty(pg_database_size(current_database())) db from terrains_blob
