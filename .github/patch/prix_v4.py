# Grille alignée sur le marché (30/11/2026) : 14,90 € le rapport ; lots 3 / 5 / 10 à 34,90 / 49,90 / 89 € ; crédits pros 10 / 30 / 100 à 89 / 239 / 690 €.
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def sub(pat, rep):
    global s
    n = len(re.findall(pat, s))
    if n != 1: print('ANCRE', n, pat[:70]); sys.exit(1)
    s = re.sub(pat, lambda m: rep, s)
sub(r"unit: \{ mode: 'payment', amount: \d+,", "unit: { mode: 'payment', amount: 1490,")
sub(r"pack2: \{ mode: 'payment', amount: \d+,", "pack2: { mode: 'payment', amount: 2980,")
sub(r"  pack3: \{ mode: 'payment', amount: \d+, credits: 3, name: 'Lot de 3 rapports d\\'urbanisme' \},",
    "  pack3: { mode: 'payment', amount: 3490, credits: 3, name: 'Lot de 3 rapports d\\'urbanisme' },\n  pack5: { mode: 'payment', amount: 4990, credits: 5, name: 'Lot de 5 rapports d\\'urbanisme' },\n  pack10: { mode: 'payment', amount: 8900, credits: 10, name: 'Lot de 10 rapports d\\'urbanisme' },")
sub(r"pro10: \{ mode: 'payment', amount: \d+,", "pro10: { mode: 'payment', amount: 8900,")
sub(r"pro30: \{ mode: 'payment', amount: \d+,", "pro30: { mode: 'payment', amount: 23900,")
sub(r"pro100: \{ mode: 'payment', amount: \d+,", "pro100: { mode: 'payment', amount: 69000,")
sub(r"/\^\(unit\|pack2\|pack3\)\$/", "/^(unit|pack2|pack3|pack5|pack10)$/")
open(p, 'w', encoding='utf-8').write(s); print('grille v4 : 14,90 / 34,90 / 49,90 / 89 ; pros 89 / 239 / 690')
