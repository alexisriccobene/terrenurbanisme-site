# Statistiques de toutes les publications (Instagram, Facebook, YouTube) -> .github/social/stats_pubs.json (chiffres uniquement)
import json, os, urllib.request, urllib.parse, urllib.error
from datetime import datetime
from zoneinfo import ZoneInfo
G='https://graph.facebook.com/v26.0'; TOKEN=os.environ['META_PAGE_TOKEN']
def api(path, **params):
    params['access_token']=TOKEN
    try:
        with urllib.request.urlopen(G+path+'?'+urllib.parse.urlencode(params), timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return {'erreur': e.read()[:200].decode(errors='replace')}
def ig(mid):
    o={}
    b=api('/'+mid, fields='media_type,media_product_type,like_count,comments_count,timestamp')
    if 'erreur' in b: return {'erreur': b['erreur'][:120]}
    o.update({k:b.get(k) for k in ('media_type','media_product_type','like_count','comments_count')})
    mets=['views','reach','saved','shares','total_interactions']
    if b.get('media_product_type')=='REELS': mets+=['ig_reels_avg_watch_time','ig_reels_video_view_total_time']
    for m in mets:
        r=api('/%s/insights'%mid, metric=m)
        try: o[m]=r['data'][0]['values'][0]['value']
        except Exception: pass
    return o
def fb(fid):
    o={}
    r=api('/%s/video_insights'%fid, metric='total_video_views,total_video_avg_time_watched,total_video_impressions_unique')
    if 'data' in r and r['data']:
        for d in r['data']: o[d['name']]=d['values'][0]['value']
        return o
    r=api('/'+fid, fields='reactions.summary(true),comments.summary(true),shares')
    if 'erreur' not in r:
        o['reactions']=r.get('reactions',{}).get('summary',{}).get('total_count'); o['comments']=r.get('comments',{}).get('summary',{}).get('total_count'); o['shares']=(r.get('shares') or {}).get('count',0)
    return o
YT={}
def yt(ids):
    key=os.environ.get('TU_ADMIN_KEY','')
    req=urllib.request.Request('https://nmoigruxnhsidrhqtzid.supabase.co/functions/v1/stripe-webhook?yt=token', data=b'{}', method='POST', headers={'x-tu-admin':key,'content-type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: tok=json.loads(r.read())['access_token']
    except Exception as e: return {'erreur':str(e)[:100]}
    out={}
    for i in range(0,len(ids),50):
        q=urllib.request.Request('https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&id='+','.join(ids[i:i+50]), headers={'Authorization':'Bearer '+tok})
        try:
            with urllib.request.urlopen(q, timeout=60) as r:
                for it in json.loads(r.read()).get('items',[]): out[it['id']]={'titre':it['snippet']['title'][:80],'publie':it['snippet']['publishedAt'], **{k:int(v) for k,v in it['statistics'].items()}}
        except Exception as e: out['erreur']=str(e)[:100]
    # toutes les vidéos de la chaîne (y compris publiées par Zernio)
    try:
        q=urllib.request.Request('https://www.googleapis.com/youtube/v3/search?part=id&forMine=true&type=video&maxResults=50', headers={'Authorization':'Bearer '+tok})
        with urllib.request.urlopen(q, timeout=60) as r: tous=[x['id']['videoId'] for x in json.loads(r.read()).get('items',[])]
        reste=[v for v in tous if v not in out]
        if reste:
            q=urllib.request.Request('https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&id='+','.join(reste), headers={'Authorization':'Bearer '+tok})
            with urllib.request.urlopen(q, timeout=60) as r:
                for it in json.loads(r.read()).get('items',[]): out[it['id']]={'titre':it['snippet']['title'][:80],'publie':it['snippet']['publishedAt'], **{k:int(v) for k,v in it['statistics'].items()}}
    except Exception as e: out['erreur_chaine']=str(e)[:100]
    return out
plan={p['id']:p for p in json.load(open('.github/social/plan.json'))}
done=json.load(open('.github/social/publie.json'))
res={'genere':datetime.now(ZoneInfo('Europe/Paris')).isoformat(timespec='minutes'),'pubs':{}}
yids=[]
for pid,v in done.items():
    p=plan.get(pid,{})
    if p.get('type')=='story' or pid.startswith('story'): continue
    e={'date':p.get('date','')[:10],'type':p.get('type') or ('carrousel' if len(p.get('images',[]))>1 else 'image'),'theme':p.get('theme','')[:90],'video':p.get('video','')}
    if v.get('instagram'): e['instagram']=ig(v['instagram'])
    if v.get('facebook'): e['facebook']=fb(v['facebook'])
    if v.get('youtube'): yids.append(v['youtube']); e['youtube_id']=v['youtube']
    res['pubs'][pid]=e
res['youtube']=yt(yids)
json.dump(res, open('.github/social/stats_pubs.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(res['pubs']),'publications')
