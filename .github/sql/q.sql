select (public.terrains_apercu(array['2A288','2A114'], 500, null, array['libre','divisible'])::jsonb - 'points') as r, (select count(*) from terrains_dispo where zone='Carte communale') as cc
