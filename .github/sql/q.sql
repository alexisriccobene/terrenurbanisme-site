select json_agg(json_build_object('insee',insee,'nom',nom,'l',n_libre,'d',n_div)) from terrains_blob where n_libre+n_div>0;
