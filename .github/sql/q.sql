select substr(b.insee,1,2) p, count(distinct b.insee) from terrains_blob b, jsonb_array_elements(b.data::jsonb) e where terrains_exclu(e->>7, e->>8) group by 1
