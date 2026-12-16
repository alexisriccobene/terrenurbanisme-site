select 'lead '||source||' offres='||coalesce(consentement_offres::text,'?') k, count(*)::text v, max(premiere_visite)::text d from leads group by 1
union all select 'remise '||motif||' '||coalesce(taux::text,'?'), count(*)::text, max(created_at)::text from remises group by 1
union all select 'remise_utilisee '||motif, count(*)::text, max(utilise_le)::text from remises where utilise_le is not null group by 1
order by 1
