select count(*) blobs, (select count(*) from terrains_passes) passes, sum(n_libre+n_div) terr from terrains_blob
