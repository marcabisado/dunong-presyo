# Builds data/commute/towns.json: a searchable point for every city and town outside the core area
# (the core area's towns are PROV_PLACES in assets/commute.js, from OpenStreetMap).
# Points: github.com/kon2raya24/ph-geo data/coords.json (GeoNames postal points, CC BY 4.0), or
#         an Overpass export of place=city|town nodes (OpenStreetMap, ODbL) when one is given, which wins.
# Province names: github.com/open-admin-data/philippines-administrative-divisions (PSA PSGC, CC BY 4.0).
# Usage: python3 -I tools/commute/towns.py PH_GEO_COORDS.json ADMIN_all-flat.ndjson OUT.json [osm-places.json]
import json,sys,collections,re,math
coords,admin,out=sys.argv[1:4];osmf=sys.argv[4] if len(sys.argv)>4 else None
prov={};reg={}
for l in open(admin):
    x=json.loads(l)
    if x['level']==2: prov[x['id'][:4]]=x['name']['en']
CORE={'0314','0354','0421','0434'} # Bulacan, Pampanga, Cavite, Laguna (NCR is region 13)
def label(name):
    name=re.sub(r'^City of (.+)$',r'\1 City',name.strip())
    name=re.sub(r'\s*\(.*?\)','',name)
    return name
T=[x for x in json.load(open(coords))['coords'] if x['region']!='13' and x['province'] not in CORE]
# GeoNames gives some towns the same point as a neighbour; those points can be far off, so they are left out
same=collections.Counter((x['lat'],x['lng']) for x in T)
rows=[];skipped=0
for x in T:
    if same[(x['lat'],x['lng'])]>1: skipped+=1;continue
    p=prov.get(x['province'],'')
    rows.append([f"{label(x['name'])}, {p}" if p else label(x['name']),x['lat'],x['lng']])
src='GeoNames postal points via ph-geo (CC BY 4.0); province names from PSA PSGC via open-admin-data (CC BY 4.0)'
if osmf:
    # OpenStreetMap town centres replace the GeoNames points where the names match within 25 km
    def hav(a,b):
        dl=math.radians(b[0]-a[0]);dn=math.radians(b[1]-a[1])
        q=math.sin(dl/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(dn/2)**2
        return 12742*math.asin(math.sqrt(q))
    nodes=[e for e in json.load(open(osmf))['elements'] if e['type']=='node' and e.get('tags',{}).get('name')]
    key=lambda n:re.sub(r'\s*city$','',re.sub(r'^city of\s+','',n.lower())).strip()
    by=collections.defaultdict(list)
    for e in nodes: by[key(e['tags']['name'])].append(e)
    moved=0
    for r in rows:
        k=key(r[0].split(',')[0]);c=[e for e in by.get(k,[]) if hav((r[1],r[2]),(e['lat'],e['lon']))<25]
        if c:
            e=min(c,key=lambda e:hav((r[1],r[2]),(e['lat'],e['lon'])));r[1],r[2]=round(e['lat'],4),round(e['lon'],4);moved+=1
    src='OpenStreetMap contributors (ODbL) and GeoNames postal points via ph-geo (CC BY 4.0); province names from PSA PSGC via open-admin-data (CC BY 4.0)'
    print('osm points used',moved)
rows.sort()
json.dump({'src':src,'towns':rows},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(len(rows),'towns; left out',skipped,'with a shared point')
