# Route interne : analyse des règles de zone pour une parcelle (liste des terrains constructibles d'une commune).
# Accès réservé à la clé de service ; l'analyse est mise en cache dans analyses_reglement.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
A = "  // Outils d'administration protégés par ADMIN_KEY"
if s.count(A) != 1: print('ANCRE', s.count(A)); sys.exit(1)
if 'zones_regles' in s: print('déjà présent'); sys.exit(0)
R = """  if (req.method === 'POST' && url.searchParams.get('zones_regles') === '1' && safeEq((req.headers.get('authorization') || '').replace(/^Bearer\\s+/i, ''), Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || '')) {
    const b = await req.json().catch(() => ({}));
    const m = b && b.parcelle;
    if (!m || !m.insee || !m.section || !m.numero) return new Response(JSON.stringify({ error: 'parcelle' }), { status: 400, headers: { 'content-type': 'application/json' } });
    const job = (async () => { try { const r = await reglementFor({ insee: String(m.insee), section: String(m.section), numero: String(m.numero), commune: String(m.commune || '') }); console.log('zones_regles', m.insee, m.section, m.numero, r && r.zone, !!(r && r.analysis)); } catch (e) { console.warn('zones_regles', String(e && e.message || e).slice(0, 200)); } })();
    // @ts-ignore EdgeRuntime est fourni par Supabase
    if (typeof EdgeRuntime !== 'undefined') EdgeRuntime.waitUntil(job); else await job;
    return new Response(JSON.stringify({ ok: true }), { headers: { 'content-type': 'application/json' } });
  }
"""
s = s.replace(A, R + A)
open(p, 'w', encoding='utf-8').write(s); print('route zones_regles ajoutée')
