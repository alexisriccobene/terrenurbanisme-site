select count(*) blobs_touches, sum(x) parcelles from (select (select count(*) from jsonb_array_elements(b.data::jsonb) e where terrains_exclu(e->>7, e->>8)) x from terrains_blob b) t where x > 0;
