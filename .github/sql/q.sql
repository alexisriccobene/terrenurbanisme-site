select zone, statut, count(*) n, round(avg(surface)) surf_moy, count(*) filter (where surface < 300) petits, count(*) filter (where feu='rouge') rouges
from terrains_rows(array['2A288']) group by 1,2 order by n desc limit 15;
