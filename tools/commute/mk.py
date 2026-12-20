# Builds data/commute/jeepney-routes.json from the DOTC 2015 GTFS (github.com/sakayph/gtfs).
# Usage: python3 -I tools/commute/mk.py path/to/gtfs data/commute/jeepney-routes.json
import csv,json,collections,sys,math
G=sys.argv[1]; OUT=sys.argv[2]
rd=lambda f:list(csv.DictReader(open(f'{G}/{f}',encoding='utf-8-sig')))
routes={r['route_id']:r for r in rd('routes.txt') if 'PUJ' in r['route_id']}
trips=collections.defaultdict(list)
for t in rd('trips.txt'):
    if t['route_id'] in routes: trips[t['route_id']].append(t['trip_id'])
first={ts[0]:rid for rid,ts in trips.items()}
seq=collections.defaultdict(list)
for st in rd('stop_times.txt'):
    if st['trip_id'] in first: seq[st['trip_id']].append((int(st['stop_sequence']),st['stop_id']))
stops={s['stop_id']:s for s in rd('stops.txt')}
idx={};S=[]
def sid(i):
    if i not in idx:
        s=stops[i];idx[i]=len(S);S.append([s['stop_name'].strip(),round(float(s['stop_lat']),5),round(float(s['stop_lon']),5)])
    return idx[i]
R=[];seen=set()
for tid,rid in first.items():
    ss=[sid(x[1]) for x in sorted(seq[tid])]
    ss=[s for k,s in enumerate(ss) if k==0 or s!=ss[k-1]]
    if len(ss)<2: continue
    key=(routes[rid]['route_long_name'],tuple(ss))
    if key in seen: continue
    seen.add(key)
    R.append([routes[rid]['route_long_name'].strip(),ss])
json.dump({'src':'DOTC/LTFRB 2015 GTFS via sakayph/gtfs','stops':S,'routes':R},open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'stops',len(R),'routes',sum(len(r[1]) for r in R),'route-stops')
