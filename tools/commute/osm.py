# Builds data/commute/osm-routes.json from Overpass JSON exports of PH bus/jeepney routes.
# Usage: python3 -I tools/commute/osm.py export1.json,export2.json data/commute/jeepney-routes.json data/commute/osm-routes.json [wide]
#   wide (used for the regional packs, tools/commute/packs.py): also keep intercity buses of companies the
#   rules below don't name (Supreme, Philtranco, ...) as provincial buses
import json,re,math,sys,collections
src,gtfs,out=sys.argv[1:4];WIDE=len(sys.argv)>4 and sys.argv[4]=='wide'
E=[];seen=set();ts=[]
for f in src.split(','):
    d=json.load(open(f));ts.append(d['osm3s']['timestamp_osm_base'])
    for e in d['elements']:
        k=(e['type'],e['id'])
        if k not in seen: seen.add(k);E.append(e)
N={e['id']:(e['lat'],e['lon']) for e in E if e['type']=='node'}
WY={e['id']:e['nodes'] for e in E if e['type']=='way'}
R=[e for e in E if e['type']=='relation']
def hav(a,b):
    dl=math.radians(b[0]-a[0]);dn=math.radians(b[1]-a[1])
    x=math.sin(dl/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(dn/2)**2
    return 12742*math.asin(math.sqrt(x))
def classify(r):
    t=r['tags'];g=lambda k:t.get(k,'');ref=g('ref');net=g('network');name=g('name')
    if ref.startswith('PNR') or ref in('1','EC','N','VNS','SNS1') or net in('BGC Bus','Love Bus','DOTr Medical Route') or 'Shuttle' in name or 'E-trike' in name: return None
    if net=='P2P' or 'P2P' in name or 'UBE Express' in name: return ('p2p',None,False)
    if 'Tricycle' in name or g('route')=='tricycle': return ('tri',None,False)
    if net=='JAPS' or 'Celyrosa' in name: return ('prov',None,False)
    if name.startswith('City Bus') or name.startswith('Minibus'): return ('bus',None,False)
    if 'UV Express' not in name and not re.search(r'\bUV\b',net) and (g('bus')=='share_taxi' or g('route')=='share_taxi' or 'Jeepney' in name or 'PUJ' in name or 'PUJ' in net or 'PUVMP' in net):
        ch=g('charge');jt=None
        if re.match(r'^T\d',ref) or re.match(r'^1[23] PHP',ch): jt='trad'
        elif re.match(r'^15 PHP/4 km \+ 2\.20',ch) or 'Modern' in name or 'PUVMP' in net: jt='mod'
        return ('jeep',jt,False)
    if net in('Victory Liner','DCBus','PH:PUB') or 'Interregional' in net or 'Inter-Regional' in net or (('Region' in net or net=='LTFRB PUB') and g('bus')!='share_taxi' and 'PUJ' not in net and not re.search(r'\bUV\b',name) and not re.match(r'^\d',ref)): return ('prov',None,False)
    if 'UV Express' in name or re.search(r'\bUV\b',net): return ('uv',None,False)
    if net in('QCityBus','Pasig Transport','PH:PUB:Pasig','Quezon City Bus Service') or g('fee')=='no': return ('bus',None,True)
    if g('bus')=='share_taxi' or g('route')=='share_taxi' or re.match(r'^T\d',ref) or 'Jeepney' in name or 'PUJ' in net:
        ch=g('charge');jt=None
        if re.match(r'^T\d',ref) or re.match(r'^1[23] PHP',ch): jt='trad'
        elif re.match(r'^15 PHP/4 km \+ 2\.20',ch): jt='mod'
        return ('jeep',jt,False)
    if 'PUB' in net and not re.match(r'^\d',ref): return None
    if re.match(r'^\d{1,2}[A-Z]?$',ref) or name.startswith('Route '): return ('bus',None,False)
    if re.match(r'^\d{3,4}',ref): return ('jeep',None,False)
    return None
def chain(r):
    pts=[]
    for m in r['members']:
        if m['type']!='way' or m['ref'] not in WY or m['role'] not in('','route'): continue
        ns=[N[n] for n in WY[m['ref']] if n in N]
        if not ns: continue
        if pts:
            e=pts[-1]
            if hav(e,ns[-1])<hav(e,ns[0]): ns=ns[::-1]
        elif len(pts)==0 and False: pass
        pts+=ns
    return pts
inMM=lambda p:14.35<=p[0]<=14.80 and 120.90<=p[1]<=121.15
def sample(pts,step=0.35,longhaul=False):
    if len(pts)<2: return []
    out=[pts[0]];acc=0
    for a,b in zip(pts,pts[1:]):
        acc+=hav(a,b)
        st=(None if longhaul else step) if inMM(b) else (2 if longhaul else 0.8)
        if st and acc>=st: out.append(b);acc=0
    if out[-1]!=pts[-1]: out.append(pts[-1])
    return out
stops={};S=[]
def sid(key,ll):
    if key not in stops: stops[key]=len(S);S.append([round(ll[0],5),round(ll[1],5)])
    return stops[key]
term={};routes=[];skipped=collections.Counter();modes=collections.Counter()
def classify_wide(r):
    c=classify(r)
    if c or not WIDE: return c
    t=r['tags'];txt=t.get('name','')+' '+t.get('network','')+' '+t.get('operator','')
    if t.get('route') in('bus','coach') and t.get('name') and not re.search(r'Shuttle|School|Medical|E-trike|Love Bus|BGC|Libreng|Loop|Carousel|PNR|Citylink',txt) and not t.get('ref','').startswith('PNR'): return ('prov',None,False)
    return None
for r in R:
    c=classify_wide(r)
    if not c: skipped[r['tags'].get('network','')]+=1;continue
    mode,jt,free=c
    nodes=[m['ref'] for m in r['members'] if m['type']=='node' and m['ref'] in N and m['role'].startswith(('platform','stop'))]
    ids=[]
    for n in nodes:
        ll=N[n]
        if ids and hav(S[ids[-1]],ll)<0.06: continue
        ids.append(sid(('n',n),ll))
    path=chain(r)
    plen=sum(hav(a,b) for a,b in zip(path,path[1:])) if path else 0
    span=sum(hav(S[a],S[b]) for a,b in zip(ids,ids[1:]))
    if len(ids)<2 or (span and plen/ max(len(ids)-1,1)>1.2):
        # too few stops: hail anywhere, sample the path
        sp=sample(path,longhaul=mode in('p2p','prov'))
        if len(sp)>=2: ids=[sid(('p',round(p[0],4),round(p[1],4)),p) for p in sp]
    if len(ids)<2: skipped['nogeom']+=1;continue
    # length factor: path length vs stop-to-stop straight lines
    span=sum(hav(S[a],S[b]) for a,b in zip(ids,ids[1:]))
    f=round(min(1.6,max(1.0,plen/span)) if plen and span else 1.1,3)
    t=r['tags']
    m=re.match(r'^\s*(?:PHP\s*)?(\d+(?:\.\d+)?)\s*(?:PHP)?\s*$',t.get('charge',''))
    charge=float(m.group(1)) if m and mode=='p2p' else None
    if mode in('p2p','prov'):
        for i,k in((0,'from'),(-1,'to')):
            if t.get(k): term[ids[i]]=t[k].strip()
    routes.append([t.get('name','').strip(),t.get('ref',''),mode,jt,1 if free else 0,f,ids,charge])
    modes[(mode,jt,free)]+=1
# names: nearest 2015 GTFS stop name within 250 m
G=json.load(open(gtfs))['stops'];grid=collections.defaultdict(list)
for nm,la,lo in G: grid[(int(la/0.004),int(lo/0.004))].append((nm,la,lo))
def clean(n): return ', '.join(dict.fromkeys(x.strip() for x in re.sub(r'\s+',' ',n).split(',') if x.strip() and x.strip()!='Manila'))
for s in S:
    best=None;bd=0.25;a,b=int(s[0]/0.004),int(s[1]/0.004)
    for i in(-1,0,1):
        for j in(-1,0,1):
            for nm,la,lo in grid[(a+i,b+j)]:
                dd=hav(s,(la,lo))
                if dd<bd: bd=dd;best=nm
    s.append(clean(best) if best else '')
for i,nm in term.items(): S[i][2]=nm;S[i].append(1)
json.dump({'src':'OpenStreetMap contributors (ODbL), export '+max(ts),'stops':S,'routes':routes},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'stops',len(routes),'routes',modes,'skipped',skipped,sum(1 for s in S if s[2])/len(S))
