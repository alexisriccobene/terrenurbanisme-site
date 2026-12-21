with t as (
 select 'dossiers' src, to_jsonb(d) j from dossiers d where to_jsonb(d)::text ilike '%orsini%'
 union all select 'terrains_achats', to_jsonb(a) from terrains_achats a where to_jsonb(a)::text ilike '%orsini%'
 union all select 'comptes', to_jsonb(c) from comptes c where to_jsonb(c)::text ilike '%orsini%'
 union all select 'remises', to_jsonb(r) from remises r where to_jsonb(r)::text ilike '%orsini%'
)
select json_agg(json_build_object('src',src,'d',(select jsonb_object_agg(k,v) from jsonb_each(j) e(k,v)
 where k !~* '(mail|nom|name|tel|phone|adresse|token|lien|url|cle|key|secret|session|stripe|client|pdf|html|json|data)' and length(v::text)<200))) from t;
