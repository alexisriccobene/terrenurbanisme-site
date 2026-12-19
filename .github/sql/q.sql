create or replace function public.terrains_exclu(n text, s text) returns boolean language sql immutable as $$
 select coalesce(s ~ '^[12][0-9]{8}$', false)
  or coalesce(upper(n) ~ '\y(SNCF|AUTOROUTES?|COPROPRIETAIRES|COPROPRIETE|ASSOCIATION SYNDICALE|ASS SYNDICALE|ASL|AFUL|CONSERVATOIRE DU LITTORAL|VOIES NAVIGABLES|ENEDIS|GRDF|AEROPORTS?|GRAND PORT|PORT AUTONOME|METROPOLE|COMMUNE|COMMUNAUTE DE COMMUNES|COMMUNAUTE D AGGLOMERATION|COMMUNAUTE URBAINE|DEPARTEMENT|REGION|COLLECTIVITE|MINISTERE|ETAT|CENTRE HOSPITALIER|CENTRE COMMUNAL|SDIS|OFFICE NATIONAL DES FORETS|ETABLISSEMENT PUBLIC)\y', false) $$;
select e->>7 nom, e->>8 siren, count(*) from terrains_blob b, jsonb_array_elements(b.data::jsonb) e
where b.insee in ('2A004','2A247','2B033','2A139','33449') and terrains_exclu(e->>7, e->>8) group by 1,2 order by 3 desc limit 40;
