select (select count(*) from auth.users where lower(email) in ('contact@terrenurbanisme.com','alexisriccobene04@gmail.com')) as comptes,
 (select count(*) from terrains_dispo) as total_corse, (select count(distinct insee) from terrains_dispo) as communes
