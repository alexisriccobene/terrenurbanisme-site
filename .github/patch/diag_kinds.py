import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
print('kinds:', sorted(set(re.findall(r"kind\s*===?\s*'(\w+)'", s))))
print('metadata:', sorted(set(re.findall(r"metadata\??\.(\w+)", s))))
print('events:', sorted(set(re.findall(r"'((?:checkout|invoice|customer)\.[\w.]+)'", s))))
print('fonctions:', [f for f in sorted(set(re.findall(r"async function (\w+)", s))) if re.search(r'(?i)checkout|paiement|fulfil|livr|unit|credit|achat', f)])
sys.exit('diagnostic seulement, pas de deploiement')
