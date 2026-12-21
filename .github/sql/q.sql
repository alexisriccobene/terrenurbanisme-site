select json_build_object(
 'ventes',(select json_agg(json_build_object('paye',paye_le,'montant',montant,'offre',offre,'parcelle',parcelle,'origine',origine,'detail',origine_detail,'referent',referent,'page',page_arrivee,'utm',utm,'promo',code_promo) order by paye_le) from ventes_origine where paye_le > now() - interval '1 day'),
 'source_compte',(select json_agg(json_build_object('source',source,'detail',detail,'cree',created_at)) from sources_clients where user_id='3c799f13-b22d-44ae-97cd-abbc2336db5f'),
 'compte_cree',(select created_at from auth.users where id='3c799f13-b22d-44ae-97cd-abbc2336db5f'),
 'autres_dossiers',(select json_agg(json_build_object('c',commune,'s',section,'n',numero,'o',origine,'d',created_at)) from dossiers where user_id='3c799f13-b22d-44ae-97cd-abbc2336db5f' and created_at < now()-interval '1 day'));
