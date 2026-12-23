select json_agg(json_build_object('d',created_at::date,'o',origine,'e',left(error,90),'ref',order_ref)) from dossiers where status='error';
