select typezone, count(*), min(libelle) ex, jsonb_typeof(min(geom::text)::jsonb) t, string_agg(distinct insee, ',') c from zonage_local group by 1
