# Marks the stops in the regional route packs (data/commute/packs/*.json) that sit on an expressway, as an "xway" list of stop
# numbers in each pack. A long-haul bus in a pack (Baguio City-One Ayala) follows NLEX, SCTEX and TPLEX, and its stops there are
# only points along the road: nobody boards or gets off on an expressway. assets/commute.js (addPack) reads the list; the core
# files get the same marks from tools/commute/extra.py.
# A stop is marked when it is not a terminal and lies within NEAR km of an expressway carriageway (highway=motorway; ramps,
# motorway_link, do not count, so a terminal beside an exit stays open). NEAR is our choice: pack stops on an expressway are
# OpenStreetMap points of the road itself, so they measure 0 m, and the nearest real stop (Dec 2026) was over 30 m away.
# Only stops south of CORE_N are marked for now. North of it (Tarlac and beyond) we have no MacArthur Highway buses, and the
# Baguio bus boarded on SCTEX stands in for them: with those stops shut, the trip check (Dec 23, 2026) sent Capas and Concepcion
# to Olongapo, Dinalupihan and Balanga by way of Manila. Lift the limit once Tarlac has its highway buses.
# Usage: python3 -I tools/commute/packs_xway.py EXPORT.json
#   EXPORT.json is an overpass-turbo.eu export of:
#     [out:json][timeout:180];
#     (way["highway"~"^motorway(_link)?$"](13.5,119.8,17.0,122.0); nwr["amenity"="bus_station"](13.5,119.8,17.0,122.0););
#     out geom;
#   The box covers Luzon from Batangas to Ilocos Sur; the Philippines has no expressway outside it except in Cebu and Davao,
#   which the packs do not ride.
import json,math,os,sys,glob,collections
NEAR=0.03
CORE_N=15.0
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
E=json.load(open(sys.argv[1]))['elements']
C=0.01;G=collections.defaultdict(list)
for e in E:
    if e['type']!='way' or e.get('tags',{}).get('highway')!='motorway': continue
    g=[(p['lat'],p['lon']) for p in e['geometry']]
    for a,b in zip(g,g[1:]):
        for i in range(int(min(a[0],b[0])/C)-1,int(max(a[0],b[0])/C)+2):
            for j in range(int(min(a[1],b[1])/C)-1,int(max(a[1],b[1])/C)+2): G[(i,j)].append((a,b))
def segd(p,a,b):
    k=111.32;c=math.cos(math.radians(p[0]));ax,ay=(a[1]-p[1])*k*c,(a[0]-p[0])*k;bx,by=(b[1]-p[1])*k*c,(b[0]-p[0])*k
    dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy;t=0 if L==0 else max(0,min(1,-(ax*dx+ay*dy)/L));return math.hypot(ax+t*dx,ay+t*dy)
for f in sorted(glob.glob(os.path.join(ROOT,'data/commute/packs/*.json'))):
    raw=open(f,encoding='utf-8').read();d=json.loads(raw)
    if 'stops' not in d: continue
    xw=[i for i,s in enumerate(d['stops']) if s[0]<CORE_N and not (len(s)>3 and s[3]) and any(segd(s[:2],a,b)<NEAR for a,b in G.get((int(s[0]/C),int(s[1]/C)),[]))]
    d.pop('xway',None)
    if xw: d['xway']=xw
    open(f,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+('\n' if raw.endswith('\n') else ''))
    print(os.path.basename(f),len(d['stops']),'stops',len(xw),'on an expressway')
