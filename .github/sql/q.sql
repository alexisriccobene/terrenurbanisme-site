select split_part(email,'@',2) dom, left(email,4) e, last_sign_in_at from auth.users where last_sign_in_at > now() - interval '3 days' order by last_sign_in_at desc limit 5
