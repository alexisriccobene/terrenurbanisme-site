import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
print('fonctions:', sorted(set(re.findall(r"(?:async )?function (\w+)\s*\(", s))))
print('actions:', sorted(set(re.findall(r"action\s*===\s*'(\w+)'", s))))
for m in re.finditer(r"custom_fields\]\[\d\]\[[a-z_]+\](?:\[[a-z_]+\])*(?:\[\d\])?(?:\[[a-z_]+\])*'\s*,\s*'([^']*)'", s): print('cf', m.group(0)[:160])
sys.exit('diagnostic seulement')
