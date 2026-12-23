# Dépose le logo de démonstration (agence fictive) dans le compte de démo TerrenUrbanisme.
import os, json, requests
REF = os.environ['REF']; SR = os.environ['SR']
d = json.load(open('.github/foncier/demande.json'))
r = requests.post(f'https://{REF}.supabase.co/storage/v1/object/logos/{d["dest"]}', data=open('.github/foncier/logo-demo.png', 'rb').read(),
                  headers={'Authorization': 'Bearer ' + SR, 'apikey': SR, 'content-type': 'image/png', 'x-upsert': 'true'}, timeout=60)
print('dépôt du logo', r.status_code)
