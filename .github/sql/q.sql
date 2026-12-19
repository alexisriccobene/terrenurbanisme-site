select insee, count(*) filter (where pm_nom is not null) pm, count(*) filter (where pm_forme is not null) forme,
 count(*) filter (where pm_nom ~* '^(COMMUNE|DEPARTEMENT|ETAT|REGION|COLLECTIVITE|SNCF|SOCIETE NATIONALE SNCF|SNCF RESEAU|CONSERVATOIRE|OFFICE NATIONAL|ETABLISSEMENT PUBLIC)') pub, count(*) tot
from terrains_rows(array['2A288','2A247','75056','33449','31555']) group by insee
