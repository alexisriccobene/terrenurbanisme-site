select pg_size_pretty(pg_database_size(current_database())) db, pg_size_pretty(pg_total_relation_size('terrains_dispo')) t, (select count(*) from terrains_dispo) n
