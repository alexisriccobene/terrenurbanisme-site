select json_agg(json_build_object('id',jobid,'nom',jobname,'cron',schedule,'actif',active,'cmd',left(command,120))) from cron.job;
