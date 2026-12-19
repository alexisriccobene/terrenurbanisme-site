insert into terrains_passes (insee, statut) values ('66221','aucun'),('57724','aucun'),('38184','aucun') on conflict (insee) do update set statut='aucun', maj=current_date
