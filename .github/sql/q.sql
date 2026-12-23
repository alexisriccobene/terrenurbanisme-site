select cron.alter_job(4, active := false);
select cron.alter_job(7, active := false);
select json_agg(json_build_object('nom',jobname,'actif',active)) from cron.job;
