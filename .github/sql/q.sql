select pm_nom, count(*) from terrains_rows(array['31555','33449','2A247']) where pm_nom is not null group by 1 order by 2 desc limit 25
