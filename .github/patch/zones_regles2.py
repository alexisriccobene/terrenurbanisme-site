# Route zones_regles : la clé de service est vérifiée auprès de l'API d'administration (format de clé indifférent).
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
A = "  if (req.method === 'POST' && url.searchParams.get('zones_regles') === '1' && safeEq((req.headers.get('authorization') || '').replace(/^Bearer\\s+/i, ''), Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || '')) {"
if s.count(A) != 1: print('ANCRE', s.count(A)); sys.exit(1)
B = """  if (req.method === 'POST' && url.searchParams.get('zones_regles') === '1') {
    const tok = (req.headers.get('authorization') || '').replace(/^Bearer\\s+/i, '');
    let okk = !!tok && safeEq(tok, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || '');
    if (!okk && tok) { try { const rr = await fetch((Deno.env.get('SUPABASE_URL') || '') + '/auth/v1/admin/users?per_page=1', { headers: { apikey: tok, Authorization: 'Bearer ' + tok } }); okk = rr.ok; } catch (_) {} }
    if (!okk) return new Response(JSON.stringify({ error: 'auth' }), { status: 401, headers: { 'content-type': 'application/json' } });"""
s = s.replace(A, B)
open(p, 'w', encoding='utf-8').write(s); print('auth zones_regles')
