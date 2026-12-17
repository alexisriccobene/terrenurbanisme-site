select count(*) total, count(pm_nom) societes, round(100.0*count(pm_nom)/count(*),1) pct from terrains_dispo where statut in ('libre','divisible')
