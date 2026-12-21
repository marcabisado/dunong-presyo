# Builds the regional route packs in data/commute/packs/ for places outside the core area
# (Metro Manila, Bulacan, Pampanga, Cavite, Laguna stay in osm-routes.json).
#
# Sources, merged in this order of trust; a later route is dropped when an earlier one already
# runs along the same streets (80% of its points within 150 m):
#   1. OpenStreetMap route relations (Overpass exports per region, converted by tools/commute/osm.py)
#   2. SafeTravelPH PARASOL GTFS (github.com/safetravelph-developer/parasol-gtfs-philippines-selected-cities, MIT):
#      GPS-traced jeepney routes for Bacolod, Baguio, Iloilo, Puerto Princesa
#   3. Lugar.ph routes (github.com/lugarph/lugar-ph-routes, ODbL): route plans traced on OSM roads for
#      Cagayan de Oro, Naga, Cebu, Davao, Iloilo, Bacolod, Tacloban, Baguio
# Routes already in the core files are dropped the same way.
#
# Usage: python3 -I tools/commute/packs.py OSM_CONVERTED_DIR PARASOL_DIR LUGAR_DIR OUT_DIR
#   OSM_CONVERTED_DIR holds <region>.json files made by osm.py from Overpass exports (may be empty)
#   PARASOL_DIR holds unzipped feeds: <city>/routes.txt etc.
import json,csv,math,os,re,sys,glob,collections
osmdir,pdir,ldir,out=sys.argv[1:5]
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
REGIONS={ # key: (name tl, name en, south, west, north, east)
 'nluzon':('Hilagang Luzon','Northern Luzon',15.0,119.4,19.2,122.6),
 'sluzon':('Timog Luzon at Bicol','Southern Luzon and Bicol',12.4,120.5,15.0,124.6),
 'west':('Mindoro at Palawan','Mindoro and Palawan',7.5,116.8,13.6,121.7),
 'visayas':('Visayas','Visayas',9.0,121.7,12.8,126.2),
 'mindanao':('Mindanao','Mindanao',4.5,121.0,10.0,127.0),
}
ORDER=['nluzon','sluzon','visayas','mindanao','west']
def region_of(p):
    for k in ORDER:
        n,e,s,w,N,E=REGIONS[k]
        if s<=p[0]<N and w<=p[1]<E: return k
    return None
def hav(a,b):
    dl=math.radians(b[0]-a[0]);dn=math.radians(b[1]-a[1])
    x=math.sin(dl/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(dn/2)**2
    return 12742*math.asin(math.sqrt(x))
def plen(pts): return sum(hav(a,b) for a,b in zip(pts,pts[1:]))
def sample(pts,step):
    if len(pts)<2: return pts
    o=[pts[0]];acc=0
    for a,b in zip(pts,pts[1:]):
        acc+=hav(a,b)
        if acc>=step: o.append(b);acc=0
    if o[-1]!=pts[-1]: o.append(pts[-1])
    return o

# ---------- route list: dicts with pts (list of [lat,lng,name,term]), name, ref, mode, jt, charge, src, f ----------
R=[]
def add(name,ref,mode,pts,src,f=None,jt=None,charge=None,free=0,step=0.35):
    if len(pts)<2: return
    line=[p[:2] for p in pts]
    L=plen(line)
    if L<0.5: return
    R.append(dict(name=name,ref=ref,mode=mode,jt=jt,free=free,charge=charge,src=src,pts=pts,f=f,len=L))

# 1. OSM (converted by osm.py; stops already sampled along the path)
for fn in sorted(glob.glob(os.path.join(osmdir,'*.json'))):
    d=json.load(open(fn));S=d['stops']
    for name,ref,mode,jt,free,f,ids,charge in d['routes']:
        add(name,ref,mode,[S[i][:2]+[S[i][2] if len(S[i])>2 else '',1 if len(S[i])>3 else 0] for i in ids],'osm',f=f,jt=jt,charge=charge,free=free)
n_osm=len(R)

# 2. PARASOL GTFS
def short(n):
    if re.search(r' - Stop \d+$',n): return ''
    parts=[x.strip() for x in n.split(',') if x.strip() and not re.match(r'^[\d\-]+$',x.strip())]
    return ', '.join(parts[:2])
PCITY={'bacolod':'Bacolod','baguio':'Baguio','iloilo':'Iloilo','pps':'Puerto Princesa'}
for city in sorted(os.listdir(pdir)):
    G=os.path.join(pdir,city)
    rd=lambda f:list(csv.DictReader(open(os.path.join(G,f),encoding='utf-8-sig')))
    routes={r['route_id']:r for r in rd('routes.txt')}
    stops={s['stop_id']:s for s in rd('stops.txt')}
    seq=collections.defaultdict(list)
    for st in rd('stop_times.txt'): seq[st['trip_id']].append((int(st['stop_sequence']),st['stop_id']))
    best={}
    for t in rd('trips.txt'):
        k=(t['route_id'],t.get('direction_id','0'))
        n=len(seq.get(t['trip_id'],[]))
        if n>=2 and (k not in best or n>best[k][0]): best[k]=(n,t['trip_id'])
    ndir=collections.Counter(rid for rid,_ in best)
    for (rid,dr),(n,tid) in sorted(best.items()):
        r=routes[rid]
        pts=[[round(float(stops[s]['stop_lat']),5),round(float(stops[s]['stop_lon']),5),short(stops[s]['stop_name']),0] for _,s in sorted(seq[tid])]
        nm=(r['route_long_name'] or r['route_short_name']).replace('–','-').strip()
        ref=r['route_short_name'].replace('Route ','').strip()
        add(f"{nm} ({PCITY.get(city,city)})",ref,'jeep',pts,'parasol',f=1.1)
        # one direction only: the jeep comes back the same way
        if ndir[rid]==1 and hav(pts[0],pts[-1])>=1.0: add(f"{nm} ({PCITY.get(city,city)})",ref,'jeep',pts[::-1],'parasol',f=1.1)
n_par=len(R)-n_osm

# 3. Lugar.ph routes
LCITY={'baguio':'Baguio','cdo':'Cagayan de Oro','cebu':'Cebu','davao':'Davao','iloilo':'Iloilo','jeepney':'Bacolod','naga':'Naga','tacloban':'Tacloban'}
for fn in sorted(glob.glob(os.path.join(ldir,'*_network.geojson'))):
    city=LCITY.get(os.path.basename(fn).replace('_jeepney_network.geojson','').replace('_network.geojson',''),'')
    for ft in json.load(open(fn))['features']:
        p=ft['properties'];g=ft['geometry']
        if g['type']!='LineString': continue
        if str(p.get('status','')).startswith(('not_','inactive','suspended')): continue
        line=[[round(c[1],5),round(c[0],5)] for c in g['coordinates']]
        sp=sample(line,0.35)
        pts=[[a,b,'',0] for a,b in sp]
        # name the sampled points nearest to the plan's landmarks
        for an in p.get('anchors',[])+p.get('return_anchors',[]):
            if 'endpoint' in an.get('name',''): continue
            ll=(an['lat'],an['lng']);i=min(range(len(pts)),key=lambda i:hav(pts[i],ll))
            if hav(pts[i],ll)<0.2 and not pts[i][2]: pts[i][2]=an['name']
        mode='uv' if 'uv' in str(p.get('mode','')).lower() else 'jeep'
        nm=p['name'].replace('–','-').strip()
        nm=f"{nm} ({city})" if city and city not in nm else nm
        add(nm,str(p.get('number','')),mode,pts,'lugar',f=1.0)
        # open lines are drawn one way; the jeep comes back along the same streets (the plan's own guess too)
        if hav(pts[0],pts[-1])>=1.0: add(nm,str(p.get('number','')),mode,pts[::-1],'lugar',f=1.0)
n_lug=len(R)-n_osm-n_par

# ---------- drop duplicates ----------
CELL=0.0015
class Index:
    def __init__(s): s.g=collections.defaultdict(list);s.segs=[]
    def add_line(s,line,rid):
        for a,b in zip(line,line[1:]):
            k=len(s.segs);s.segs.append((a,b,rid))
            for p in (a,b,((a[0]+b[0])/2,(a[1]+b[1])/2)): s.g[(int(p[0]/CELL),int(p[1]/CELL))].append(k)
    def near_routes(s,p,km=0.15):
        out=set();ci,cj=int(p[0]/CELL),int(p[1]/CELL)
        for i in range(-2,3):
            for j in range(-2,3):
                for k in s.g.get((ci+i,cj+j),()):
                    a,b,rid=s.segs[k]
                    if rid in out: continue
                    if segdist(p,a,b)<=km: out.add(rid)
        return out
def segdist(p,a,b):
    # small-area planar approximation in km
    kx=111.32*math.cos(math.radians(p[0]));ky=110.57
    ax,ay=(a[1]-p[1])*kx,(a[0]-p[0])*ky;bx,by=(b[1]-p[1])*kx,(b[0]-p[0])*ky
    dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,-(ax*dx+ay*dy)/L))
    return math.hypot(ax+t*dx,ay+t*dy)
def dense(line,step=0.15):
    o=[line[0]]
    for a,b in zip(line,line[1:]):
        d=hav(a,b);n=int(d/step)
        for k in range(1,n+1): o.append((a[0]+(b[0]-a[0])*k/(n+1),a[1]+(b[1]-a[1])*k/(n+1)))
        o.append(b)
    return o
idx=Index();kept=[];lines={}
def pos(line,p):
    return min(range(len(line)-1),key=lambda i:segdist(p,line[i],line[i+1])) if len(line)>1 else 0
def same_dir(line,other):
    # does `line` run the same way as `other`? (loops count as both ways)
    if hav(other[0],other[-1])<1.0 or hav(line[0],line[-1])<1.0: return True
    return pos(other,line[0])<=pos(other,line[-1])
# core routes count as already present
core=json.load(open(os.path.join(ROOT,'data/commute/osm-routes.json')))
for r in core['routes']:
    line=[core['stops'][i][:2] for i in r[6]]
    rid=('core',len(lines));lines[rid]=line;idx.add_line(line,rid)
core_names={(r[2],r[0].strip().lower()) for r in core['routes']}
inMM=lambda p:14.35<=p[0]<=14.80 and 120.90<=p[1]<=121.15
dropped=collections.Counter();why=[]
for r in R:
    line=[p[:2] for p in r['pts']]
    # Metro Manila is curated in the core files (tools/commute/extra.py drops broken relations there)
    if all(inMM(p) for p in line): dropped[(r['src'],'Metro Manila')]+=1;continue
    if (r['mode'],r['name'].strip().lower()) in core_names: dropped[(r['src'],'same name in core')]+=1;continue
    pts=dense(line)
    cnt=collections.Counter()
    for p in pts:
        for rid in idx.near_routes(p): cnt[rid]+=1
    dup=[rid for rid,c in cnt.items() if c>=0.8*len(pts)]
    # a long route is not a duplicate of a short one it merely overlaps; require the other route not to be much shorter
    dup=[rid for rid in dup if (rid[0]=='core' or 0.6*r['len']<=kept[rid[1]]['len']<=1.35*r['len']) and same_dir(line,lines[rid])]
    if dup:
        dropped[(r['src'],'same streets')]+=1;why.append((r['src'],r['name'],'core' if dup[0][0]=='core' else kept[dup[0][1]]['name']));continue
    rid=('k',len(kept));kept.append(r);lines[rid]=line;idx.add_line(line,rid)

# ---------- write one pack per region ----------
os.makedirs(out,exist_ok=True)
packs={k:{'stops':[],'routes':[],'key':{}} for k in REGIONS}
for r in kept:
    mid=r['pts'][len(r['pts'])//2]
    k=region_of(mid) or region_of(r['pts'][0])
    if not k: dropped[(r['src'],'outside regions')]+=1;continue
    P=packs[k];ids=[]
    for la,lo,nm,term in r['pts']:
        key=(round(la,4),round(lo,4))
        if key not in P['key']: P['key'][key]=len(P['stops']);P['stops'].append([round(la,5),round(lo,5),nm or ''] + ([1] if term else []))
        else:
            s=P['stops'][P['key'][key]]
            if nm and not s[2]: s[2]=nm
            if term and len(s)<4: s.append(1)
        i=P['key'][key]
        if not ids or ids[-1]!=i: ids.append(i)
    if len(ids)<2: continue
    span=sum(hav(P['stops'][a],P['stops'][b]) for a,b in zip(ids,ids[1:]))
    f=r['f'] or 1.1
    if r['src']!='osm': f=round(min(1.6,max(1.0,r['len']/span)) if span else 1.1,3)
    P['routes'].append([r['name'],r['ref'],r['mode'],r['jt'],r['free'],f,ids,r['charge'],r['src']])
SRC={'osm':'OpenStreetMap contributors (ODbL)','parasol':'SafeTravelPH PARASOL GTFS (MIT)','lugar':'Lugar.ph routes (ODbL)'}
index=[]
for k,P in packs.items():
    if not P['routes']: continue
    la=[s[0] for s in P['stops']];lo=[s[1] for s in P['stops']]
    srcs=sorted({r[8] for r in P['routes']})
    json.dump({'src':'; '.join(SRC[s] for s in srcs),'stops':P['stops'],'routes':P['routes']},open(os.path.join(out,k+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
    modes=collections.Counter(r[2] for r in P['routes'])
    index.append({'key':k,'name':REGIONS[k][:2],'bbox':[round(min(la),3),round(min(lo),3),round(max(la),3),round(max(lo),3)],'routes':len(P['routes']),'modes':dict(modes),'src':srcs,'bytes':os.path.getsize(os.path.join(out,k+'.json'))})
json.dump({'packs':index},open(os.path.join(out,'index.json'),'w'),ensure_ascii=False,indent=1)
print('in: osm',n_osm,'parasol',n_par,'lugar',n_lug)
print('dropped',dict(dropped))
for p in index: print(p['key'],p['routes'],p['modes'],p['bytes'])
if os.environ.get('WHY'):
    for w in why: print('dup',*w)
