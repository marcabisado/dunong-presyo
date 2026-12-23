# Finds the stretches of each route that run on an expressway, so the planner can time them at expressway speeds
# (XSPD in assets/commute.js) instead of city speeds. A stretch is the hop between two stops next to each other on a route.
# Output, as lists of [route number, hop number, percent of the hop on the expressway]:
#   data/commute/extra-routes.json: "xseg_osm" for the routes of osm-routes.json and "xseg" for its own routes
#   data/commute/packs/<region>.json: "xseg"
# tools/commute/extra.py rewrites extra-routes.json, so run this again after it.
# Usage: python3 -I tools/commute/xseg.py EXPORT.json     (the same Overpass export as tools/commute/packs_xway.py)
#
# We have no street path for a hop, only its two stops, so a hop counts as expressway by one of two rules (all numbers ours):
#   B. the hop belongs to a run of stops in a row that are all points of the expressway itself (within ON km of a carriageway,
#      and named after an expressway or toll gate, or not named: XNAME) and the run is at least B_MIN km long: all of it. The
#      name keeps out stops on a service road or on the avenue under an elevated expressway, which are just as close.
#   A. the hop is at least A_MIN km as the crow flies, which city buses do not do without stopping, and at least A_SHARE of the
#      points along the straight line between its stops lie within TOL km of a carriageway (TOL grows with the hop, since the
#      straight line cuts the corners the road takes): that share of it.
# Ramps (motorway_link) do not count.
# Jeeps may not use expressways, and several jeep routes in the data are drawn along SLEX when they run on its service roads,
# so a jeep route counts only when its own name says it takes the expressway (JEEP_OK).
import json,math,os,sys,glob,collections
ON,B_MIN,A_MIN,A_SHARE=0.03,3.0,4.0,0.3
tol=lambda km:min(1.0,0.3+0.05*km)
import re
XNAME=re.compile(r'express|expy|skyway|slex|nlex|sctex|tplex|cavitex|calax|naiax|toll',re.I)
JEEP_OK=re.compile(r'slex|nlex|express|skyway|cavitex',re.I)
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
E=json.load(open(sys.argv[1]))['elements']
C=0.02;G=collections.defaultdict(list)
for e in E:
    if e['type']!='way' or e.get('tags',{}).get('highway')!='motorway': continue
    g=[(p['lat'],p['lon']) for p in e['geometry']]
    for a,b in zip(g,g[1:]):
        for i in range(int(min(a[0],b[0])/C)-1,int(max(a[0],b[0])/C)+2):
            for j in range(int(min(a[1],b[1])/C)-1,int(max(a[1],b[1])/C)+2): G[(i,j)].append((a,b))
def hav(a,b):
    dl=math.radians(b[0]-a[0]);dn=math.radians(b[1]-a[1]);x=math.sin(dl/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(dn/2)**2
    return 12742*math.asin(math.sqrt(x))
def segd(p,a,b):
    k=111.32;c=math.cos(math.radians(p[0]));ax,ay=(a[1]-p[1])*k*c,(a[0]-p[0])*k;bx,by=(b[1]-p[1])*k*c,(b[0]-p[0])*k
    dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy;t=0 if L==0 else max(0,min(1,-(ax*dx+ay*dy)/L));return math.hypot(ax+t*dx,ay+t*dy)
memo={}
def dist(p):   # km to the nearest carriageway, at most about 1 km away (the grid cells searched)
    k=(round(p[0],5),round(p[1],5))
    if k not in memo: memo[k]=min((segd(p,a,b) for a,b in G.get((int(p[0]/C),int(p[1]/C)),[])),default=9)
    return memo[k]
def hops(S,routes,ids_of,skip):
    out=[]
    for r,R in enumerate(routes):
        if skip(R): continue
        ids=ids_of(R);on=[dist(S[i][:2])<ON and (not S[i][2] or bool(XNAME.search(S[i][2]))) for i in ids];run=set();k=0
        while k<len(ids):
            if not on[k]: k+=1;continue
            m=k
            while m+1<len(ids) and on[m+1]: m+=1
            if sum(hav(S[ids[x]][:2],S[ids[x+1]][:2]) for x in range(k,m))>=B_MIN: run.update(range(k,m))
            k=m+1
        for k,(i,j) in enumerate(zip(ids,ids[1:])):
            a,b=S[i][:2],S[j][:2];km=hav(a,b)
            if k in run: out.append([r,k,100]);continue
            if km<A_MIN: continue
            n=max(2,round(km/0.25));t=tol(km)
            share=sum(dist((a[0]+(b[0]-a[0])*x/n,a[1]+(b[1]-a[1])*x/n))<t for x in range(n+1))/(n+1)
            if share>=A_SHARE: out.append([r,k,round(share*100)])
    return out
# provincial buses and the expressway P2P buses already have their own speeds; trains and ferries do not use roads
road=lambda R:R[2] not in('jeep','bus','uv','p2p') or R[2]=='jeep' and not JEEP_OK.search(R[0])
dump=lambda p,d,raw:open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+('\n' if raw.endswith('\n') else ''))
ep=os.path.join(ROOT,'data/commute/extra-routes.json');raw=open(ep,encoding='utf-8').read();ex=json.loads(raw)
osm=json.load(open(os.path.join(ROOT,'data/commute/osm-routes.json'),encoding='utf-8'))
fast=set(ex.get('fast',[]))
ex['xseg_osm']=hops(osm['stops'],osm['routes'],lambda R:R[6],road)
ex['xseg']=hops(ex['stops'],ex['routes'],lambda R:R[6],lambda R:road(R) or R[0] in fast)
dump(ep,ex,raw);print('osm-routes',len(ex['xseg_osm']),'hops; extra-routes',len(ex['xseg']),'hops')
for f in sorted(glob.glob(os.path.join(ROOT,'data/commute/packs/*.json'))):
    raw=open(f,encoding='utf-8').read();d=json.loads(raw)
    if 'stops' not in d: continue
    x=hops(d['stops'],d['routes'],lambda R:R[6],road);d.pop('xseg',None)
    if x: d['xseg']=x
    dump(f,d,raw);print(os.path.basename(f),len(x),'hops')
