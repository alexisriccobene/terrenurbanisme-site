select json_agg(json_build_object('insee',insee,'nom',nom,'p',left((data->0)::text,120))) from terrains_blob where insee in ('33063','59350','06088','44109','67482','35238');
