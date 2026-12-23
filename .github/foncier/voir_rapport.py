# Télécharge un rapport foncier entreprises (bucket foncier) et rend ses pages en images pour relecture.
import os, sys, json, requests, fitz
REF = os.environ['REF']; SR = os.environ['SR']
path = json.load(open('.github/foncier/demande.json'))['pdf']
r = requests.get(f'https://{REF}.supabase.co/storage/v1/object/foncier/{path}', headers={'Authorization': 'Bearer ' + SR, 'apikey': SR}, timeout=60)
print('téléchargement', r.status_code, len(r.content))
open('/tmp/out/rapport.pdf', 'wb').write(r.content)
d = fitz.open('/tmp/out/rapport.pdf'); print('pages', len(d))
for i, p in enumerate(d):
    p.get_pixmap(dpi=60).save(f'/tmp/out/p{i+1:02d}.png')
open('/tmp/out/texte.txt', 'w').write('\n\n=== PAGE ===\n'.join(p.get_text() for p in d))
