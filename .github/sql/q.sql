select json_build_object(
 'communes_avec_terrains',(select count(*) from terrains_communes),
 'terrains',(select sum(coalesce(nb,0)) from terrains_communes),
 'passes',(select json_object_agg(statut,n) from (select statut,count(*) n from terrains_passes group by 1) x)
);
