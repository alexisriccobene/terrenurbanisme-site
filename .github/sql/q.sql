create or replace function public.terrains_exclu(n text, s text) returns boolean language sql immutable as $$
 select coalesce(s ~ '^[12][0-9]{8}$', false)
  or coalesce(upper(n) ~ '(^|[^A-Z])(SNCF|AUTOROUTES?|COPROPRI|SYNDICAT DES COPRO|SYND\.? (DES )?COPRO|ASS(OCIATION)? SYNDICALE|^ASL |^AFUL|FONCIA|CONSERVATOIRE DU LITTORAL|VOIES NAVIGABLES|ENEDIS|RTE RESEAU|GRDF|AEROPORT|GRAND PORT|PORT AUTONOME|METROPOLE|COMMUNE DE|COMMUNAUTE (DE|D AGGLO|URBAINE)|DEPARTEMENT|REGION|COLLECTIVITE|MINISTERE|ETAT FRANCAIS|CENTRE HOSPITALIER|CENTRE COMMUNAL|SDIS|OFFICE NATIONAL DES FORETS|EPF |ETABLISSEMENT PUBLIC)', false) $$;
select substr(b.insee,1,2) d, b.insee, b.nom, b.n_libre+b.n_div avant,
 (select count(*) from jsonb_array_elements(b.data::jsonb) e where terrains_exclu(e->>7, e->>8)) exclus
from terrains_blob b where b.insee in ('2A247','2A288','2A114','2A041','2A004','2B033','2A139','2B050','2A249','2B251','2A032','2B148','2A092','2B123','2B093','2B120','2B096','2A142','75056','31555','33449')
order by 1,2;
