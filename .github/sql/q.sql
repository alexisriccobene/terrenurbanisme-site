select json_build_object(
 'passes',(select json_object_agg(statut,n) from (select statut,count(*) n from terrains_passes group by 1) x),
 'blobs',(select count(*) from terrains_blob),
 'sans_zonage_ex',(select json_agg(insee) from (select insee from terrains_passes where statut='sans_zonage' order by random() limit 12) x));
