select coalesce(pm_forme,'(particulier)') k, count(*)::text v, max(pm_nom) d from terrains_dispo where insee='2A288' group by 1 order by count(*) desc limit 20
