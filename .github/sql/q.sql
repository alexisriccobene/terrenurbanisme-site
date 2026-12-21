select json_agg(json_build_object('paye',paye_le,'montant',montant,'offre',offre,'origine',origine,'page',page_arrivee,'ref',referent,'g',left(utm,12)) order by paye_le) from ventes_origine;
