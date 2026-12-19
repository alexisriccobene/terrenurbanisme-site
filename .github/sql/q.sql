with n as (
  select b.insee, coalesce(jsonb_agg(e) filter (where not terrains_exclu(e->>7, e->>8)), '[]'::jsonb) d
  from terrains_blob b, jsonb_array_elements(b.data::jsonb) e
  where b.insee like '76%' and exists (select 1 from jsonb_array_elements(b.data::jsonb) x where terrains_exclu(x->>7, x->>8))
  group by b.insee)
update terrains_blob b set data = n.d::text,
  n_libre = (select count(*) from jsonb_array_elements(n.d) e where e->>3 = 'l'),
  n_div = (select count(*) from jsonb_array_elements(n.d) e where e->>3 = 'd'), maj = current_date
from n where b.insee = n.insee;
