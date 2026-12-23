# Synthèse : les cases d'indicateurs coupaient la valeur à 2 lignes (ex. « Retrait-gonflement des » sans « argiles »).
# Le texte réduit sa taille si besoin et passe sur 3 lignes ; points de suspension seulement en tout dernier recours.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def one(a, b):
    global s
    if s.count(a) != 1: sys.exit('ancre introuvable : ' + a[:60])
    s = s.replace(a, b)
one("const cols = 3, gw = (CW - 2 * 10) / cols, gh = 58;", "const cols = 3, gw = (CW - 2 * 10) / cols, gh = 66;")
one("      wrap(it.value, B, 10, gw - 24).slice(0, 2).forEach((l, j) => page.drawText(l, { x: gx + 12, y: gy - 35 - j * 12.5, size: 10, font: B, color: C.ink }));",
    "      let vs = 10, vl = wrap(it.value, B, 10, gw - 24);\n"
    "      if (vl.length > 2) { vs = 9; vl = wrap(it.value, B, 9, gw - 24); }\n"
    "      if (vl.length > 2) { vs = 8.2; vl = wrap(it.value, B, 8.2, gw - 24); }\n"
    "      if (vl.length > 3) { vl = vl.slice(0, 3); let l3 = vl[2]; while (l3 && tw(l3 + '…', B, vs) > gw - 24) l3 = l3.replace(/\\s*\\S+$/, ''); vl[2] = (l3 || vl[2]) + '…'; }\n"
    "      vl.forEach((l, j) => page.drawText(l, { x: gx + 12, y: gy - 33 - j * (vs * 1.22), size: vs, font: B, color: C.ink }));")
open(p, 'w', encoding='utf-8').write(s)
print('cases de synthèse corrigées')
