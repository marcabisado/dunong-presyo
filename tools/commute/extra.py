# Builds data/commute/extra-routes.json: routes that Google Maps showed (Dec 2026) but our OpenStreetMap build lacks.
# 1. BGC Bus routes, taken from an Overpass export (osm.py skips network=BGC Bus); the Night Route is left out.
# 2. A few long-haul buses OSM has no relation for, typed in by hand from Google Maps transit directions.
# Same format as osm-routes.json, plus a source per route ('osm' or 'manual').
# Usage: python3 -I tools/commute/extra.py export.json data/commute/extra-routes.json
import json,math,sys
src,out=sys.argv[1:3]
def hav(a,b):
    dl=math.radians(b[0]-a[0]);dn=math.radians(b[1]-a[1])
    x=math.sin(dl/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(dn/2)**2
    return 12742*math.asin(math.sqrt(x))
S=[];idx={};R=[]
def sid(key,lat,lng,name='',term=0):
    if key not in idx:
        idx[key]=len(S);S.append([round(lat,5),round(lng,5),name]+([1] if term else []))
    return idx[key]

# --- BGC Bus (OpenStreetMap). Google Maps showed a ₱12 fare on the West routes (Dec 2026); we use it for every route.
BGC_FARE=12
E=json.load(open(src))['elements']
N={e['id']:e for e in E if e['type']=='node'}
for r in E:
    t=r.get('tags',{})
    if r['type']!='relation' or t.get('network')!='BGC Bus' or t.get('ref')=='NR': continue
    ids=[]
    for m in r['members']:
        if m['type']!='node' or m['ref'] not in N or not m['role'].startswith(('platform','stop')): continue
        n=N[m['ref']];ll=(n['lat'],n['lon'])
        if ids and hav(S[ids[-1]][:2],ll)<0.06: continue
        ids.append(sid(('n',n['id']),*ll,n.get('tags',{}).get('name','')))
    if len(ids)<2: continue
    R.append([t.get('name','').strip(),t.get('ref',''),'bus',None,0,1.15,ids,BGC_FARE,'osm'])

# --- Hand-entered routes. Stops are terminals from OpenStreetMap; f = road length over straight-line length (our estimate).
# (name, operator ref, mode, f, fixed fare or None, [(stop name, lat, lng), ...])
MANUAL=[
 # Google Maps: "Alabang Town Center - Greenbelt 5", RRCG P2P, ₱110, non-stop
 ('Alabang Town Center–Greenbelt 5 P2P','RRCG','p2p',1.25,110,[('Alabang Town Center P2P Bus Station',14.42413,121.03179),('Greenbelt 5',14.55317,121.0216)]),
 # Google Maps: "Calamba - One Ayala", Saint Rose Transit, non-stop from One Ayala
 ('Calamba–One Ayala','Saint Rose','prov',1.25,None,[('One Ayala',14.55029,121.02816),('SM City Calamba',14.20311,121.15782)]),
 # Google Maps: "Cubao - Hagonoy", First North Luzon Transit, Cubao to Malolos non-stop. Its Cubao stop is the Five Star terminal on EDSA.
 ('Cubao–Hagonoy via Malolos','FNLT','prov',1.35,None,[('Five Star Cubao Terminal',14.62382,121.04968),('Malolos (Cubao bus stop)',14.85262,120.8164),('First North Luzon Transit Hagonoy Terminal',14.83361,120.73403)]),
]
for name,ref,mode,f,fare,st in MANUAL:
    ids=[sid(('m',n),la,lo,n,1) for n,la,lo in st]
    R.append([name,ref,mode,None,0,f,ids,fare,'manual'])
    R.append([name,ref,mode,None,0,f,ids[::-1],fare,'manual'])
json.dump({'src':'BGC Bus from OpenStreetMap contributors (ODbL); other routes typed in from Google Maps transit directions, Dec 2026','stops':S,'routes':R},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'stops',len(R),'routes',[r[0] for r in R])
