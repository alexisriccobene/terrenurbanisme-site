# Assistant et e-mails : grille du 30/11/2026 (14,90 € ; lots 3/5/10 ; crédits pros 10/30/100 à 89/239/690 €).
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def sub(pat, rep, n_ok=(1,)):
    global s
    n = len(re.findall(pat, s))
    if n not in n_ok: print('ANCRE', n, pat[:70]); sys.exit(1)
    s = re.sub(pat, lambda m: rep, s)
sub(r"- Particuliers : [^\n]*", "- Particuliers : 14,90 € le rapport ; lot de 3 à 34,90 € (11,63 € le rapport) ; lot de 5 à 49,90 € (9,98 € le rapport) ; lot de 10 à 89 € (8,90 € le rapport). Rapports d'un lot sans limite de durée.")
sub(r"- Professionnels, crédits sans limite de durée : [^\n]*", "- Professionnels, crédits sans limite de durée : 10 rapports 89 € (8,90 €), 30 rapports 239 € (7,97 €), 100 rapports 690 € (6,90 €). Logo et coordonnées du professionnel sur chaque rapport, crédits partagés entre collaborateurs.")
sub(r"const PK = \[\[[^\n]*\]\];", "const PK = [['unit', 1, 14.9, 'rapport à l\\'unité'], ['pack3', 3, 34.9, 'lot de 3'], ['pack5', 5, 49.9, 'lot de 5'], ['pack10', 10, 89, 'lot de 10'], ['pro30', 30, 239, '30 crédits'], ['pro100', 100, 690, '100 crédits']];")
sub(r"if \(n === 1\) return '[^']*';", "if (n === 1) return '1 rapport : 14,90 €.';")
sub(r"if \(n === 2\) return '[^']*';", "if (n === 2) return '2 rapports : 2 × 14,90 € = 29,80 €, ou le lot de 3 à 34,90 € pour un rapport de plus, utilisable quand vous voulez.';")
sub(r"if \(n === 3\) return '[^']*';", "if (n === 3) return '3 rapports : lot de 3 à 34,90 €, soit 11,63 € le rapport.';")
sub(r"100 crédits à \d+ € \(\d+,\d+ € le rapport\)", "100 crédits à 690 € (6,90 € le rapport)", (0, 1))
open(p, 'w', encoding='utf-8').write(s); print('assistant : grille v4')
