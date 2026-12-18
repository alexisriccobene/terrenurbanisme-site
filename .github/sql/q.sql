select count(*) n, count(*) filter (where user_id is null) sans_user from comptes
