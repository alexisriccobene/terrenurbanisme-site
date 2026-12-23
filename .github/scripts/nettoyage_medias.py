# Supprime du dépôt les vidéos et images déjà publiées sur tous leurs réseaux (elles restent en ligne sur les réseaux).
# Une publication est terminée quand chaque réseau prévu l'a reçue, ou 7 jours après sa date (échec définitif).
# On garde tout fichier encore utilisé par une publication à venir ou non terminée.
import json, os, glob
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
IMG = '.github/social/img/'
plan = json.load(open('.github/social/plan.json', encoding='utf-8'))
pub = json.load(open('.github/social/publie.json', encoding='utf-8'))
pub_tk = json.load(open('.github/social/publie_tiktok.json', encoding='utf-8')) if os.path.exists('.github/social/publie_tiktok.json') else {}
now = datetime.now(ZoneInfo('Europe/Paris')).replace(tzinfo=None)
def fichiers(p): return [f for f in [p.get('video'), p.get('video_tiktok')] + list(p.get('images') or []) if f]
def termine(p):
    d = datetime.fromisoformat(p['date'][:16])
    if d > now: return False
    if d < now - timedelta(days=7): return True
    a, b = pub.get(p['id'], {}), pub_tk.get(p['id'], {})
    return all(a.get(r) or b.get(r) for r in p.get('reseaux', []))
garder = {f for p in plan if not termine(p) for f in fichiers(p)}
suppr, poids = [], 0
for f in glob.glob(IMG + '*'):
    n = os.path.basename(f)
    if n.lower().rsplit('.', 1)[-1] not in ('mp4', 'mov', 'jpg', 'jpeg', 'png', 'webp') or n in garder: continue
    poids += os.path.getsize(f); os.remove(f); suppr.append(n)
for f in glob.glob('.github/visuels/reels/*.mp4'): poids += os.path.getsize(f); os.remove(f); suppr.append(os.path.basename(f))
print(len(suppr), 'fichiers supprimés,', round(poids / 1e6), 'Mo libérés ; gardés :', len(garder))
