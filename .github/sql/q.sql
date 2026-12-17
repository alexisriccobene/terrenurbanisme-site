select statut||' '||typezone||' '||zone k, count(*)::text v, round(avg(surface))::text d from terrains_dispo where insee='2A288' group by 1 order by count(*) desc limit 30
