create or replace function public.terrains_exclu(n text, s text) returns boolean language sql immutable as $$
 select coalesce(s ~ '^[12][0-9]{8}$', false)
  or coalesce(upper(n) ~ '\y(SNCF|AUTOROUTES?|COPROPRIETAIRES|COPROPRIETE|ASSOCIATION SYNDICALE|ASS SYNDICALE|ASL|AFUL|CONSERVATOIRE DU LITTORAL|VOIES NAVIGABLES|ENEDIS|GRDF|AEROPORTS?|GRAND PORT|PORT AUTONOME)\y', false) $$;
select pg_typeof(data) t, count(*) from terrains_blob group by 1;
