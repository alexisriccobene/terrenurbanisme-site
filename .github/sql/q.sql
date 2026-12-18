select jobname, schedule, left(regexp_replace(command,'(Bearer|apikey|key)[^,)]*','[x]','gi'),140) cmd from cron.job
