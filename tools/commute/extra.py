# Builds data/commute/extra-routes.json: routes that Google Maps showed (Dec 2026) but our OpenStreetMap build lacks.
# 1. BGC Bus routes, taken from an Overpass export (osm.py skips network=BGC Bus); the Night Route is left out.
# 2. A few long-haul buses OSM has no relation for, typed in by hand from Google Maps transit directions.
# Same format as osm-routes.json, plus a source per route ('osm' or 'manual').
# 3. Which OSM route stops are on an expressway (see XWAY below).
# Usage: python3 -I tools/commute/extra.py export.json data/commute/osm-routes.json data/commute/extra-routes.json
import json,math,sys
src,osm_path,out=sys.argv[1:4]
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
 # Fare: RRCG's own notice of Dec 17, 2026 (via pamasahe.com, which links RRCG's Facebook post): P127 regular, P102 discounted.
 ('Alabang Town Center–Greenbelt 5 P2P','RRCG','p2p',1.25,127,[('Alabang Town Center P2P Bus Station',14.42413,121.03179),('Greenbelt 5',14.55317,121.0216)]),
 # Google Maps (Dec 23, 2026): "Alabang Town Center - Market Market Mall", non-stop, 30 min. HM Transport; ₱120 (Sakay.ph route
 # explorer). Six trips a day each way: see SCHED below.
 ('Alabang Town Center–Market Market P2P','HM Transport','p2p',1.25,120,[('Alabang Town Center P2P Bus Station',14.42413,121.03179),('Market Market Transport Hub',14.54807,121.05587)]),
 # Sakay.ph route explorer and Google Maps (Dec 23, 2026): on weekdays the Vista Mall Taguig P2P (Genesis) runs to One Ayala, not
 # to Trasierra as the OpenStreetMap route has it; Sakay lists the Trasierra run for Saturdays only. The OSM pair is in DROP.
 # Fares: Sakay's P55, which could not be checked against the operator, so it shows as an estimate (FARE_EST).
 # Sakay.ph route explorer (explore.sakay.ph/routes/P2P:R_Y37JH3M, read Dec 24, 2026): RRCG's Cainta bus runs between One Ayala and
 # Sierra Valley, weekdays only, P90. The OpenStreetMap route (One Ayala to Robinsons Cainta, no timetable, no fare) is in DROP: it was
 # offered at any hour for P38. Sakay's page also lets riders off at Robinsons Galleria on the way out; that stop is not entered.
 ('One Ayala–Sierra Valley Cainta P2P','RRCG','p2p', 1.3, 90, [('One Ayala', 14.55029, 121.02816), ('Sierra Valley Cainta', 14.58208, 121.13229)]),
 ('Vista Mall Taguig–One Ayala P2P','Genesis','p2p', 1.3, 55, [('Vista Mall Taguig', 14.5318, 121.07219), ('One Ayala', 14.55029, 121.02816)]),
 ('Vista Mall Taguig–Trasierra Makati P2P (Saturdays)','Genesis','p2p', 1.3, 55, [('Vista Mall Taguig', 14.5318, 121.07219), ('Trasierra', 14.55205, 121.0183)]),
 # UBE Express's own booking site (ubeexpresstickets.com, timetable checked Dec 10, 2026): NAIA–PITX P172, NAIA–Nuvali P345.
 ('NAIA Terminal 3–PITX (UBE Express)', 'UBE Express', 'p2p', 1.3, 172, [('NAIA Terminal 3', 14.51997, 121.01483), ('PITX', 14.51081, 120.99166)]),
 ('NAIA Terminal 3–Nuvali (UBE Express)', 'UBE Express', 'p2p', 1.25, 345, [('NAIA Terminal 3', 14.51997, 121.01483), ('Nuvali Transport Terminal', 14.23647, 121.0555)]),
 # Google Maps: "Calamba - One Ayala", Saint Rose Transit, non-stop from One Ayala
 ('Calamba–One Ayala','Saint Rose','prov',1.25,None,[('One Ayala',14.55029,121.02816),('SM City Calamba',14.20311,121.15782)]),
 # Google Maps: "Cubao - Hagonoy", First North Luzon Transit, Cubao to Malolos non-stop. Its Cubao stop is the Five Star terminal on EDSA.
 ('Cubao–Hagonoy via Malolos','FNLT','prov',1.35,None,[('Five Star Cubao Terminal',14.62382,121.04968),('Malolos (Cubao bus stop)',14.85262,120.8164),('First North Luzon Transit Hagonoy Terminal',14.83361,120.73403)]),
 # Rome2Rio and local guides: from Manila you reach Floridablanca by bus to San Fernando or Lubao, then jeep. OSM has no jeep routes there.
 # Google Maps check of all trip-checker trips (Dec 21, 2026; tools/commute/gmaps.py). Stops are the ones Google lists;
 # where we have no terminal in OSM we use the town's point (data/commute/towns.json), so walk/tricycle ends are rough.
 # Google Maps: "Alabang - Greenhills", RRCG P2P, non-stop, 37 min; drops off on Ortigas Ave beside Greenhills Shopping Center
 ('Alabang Town Center–Greenhills P2P','RRCG','p2p',1.3,None,[('Alabang Town Center P2P Bus Station',14.42413,121.03179),('Greenhills (Ortigas Ave)',14.60278,121.05006)]),
 # Google Maps: "Lubao, Pampanga - Clark Airport", Genesis: Clark Airport, SM Clark, San Fernando (non-stop on NLEX), Lubao
 ('Clark Airport–Lubao via SM Clark, San Fernando','Genesis','prov',1.3,None,[('Clark International Airport Terminal 2',15.19593,120.56072),('SM City Clark Bus Station',15.16705,120.58013),('Robinsons Starmills Bus Terminal, San Fernando',15.04865,120.69977),('Lubao Municipal Hall',14.92638,120.58937)]),
 # Google Maps: "Olongapo - Tarlac City", Victory Liner, non-stop on SCTEX, 2 h 36
 ('Olongapo–Tarlac City','Victory Liner','prov',1.3,None,[('Victory Liner Olongapo',14.8388,120.28321),('Tarlac City',15.4802,120.5979)]),
 # Google Maps: "Balanga, Bataan - Baguio", Genesis, via Tarlac; stops on the Roman Highway (Abucay, Orani, Hermosa, Dinalupihan)
 ('Balanga–Baguio via Tarlac','Genesis','prov',1.3,None,[('Balanga',14.6761,120.5361),('Abucay',14.7335,120.5336),('Orani',14.8006,120.5371),('Hermosa',14.8314,120.5081),('Dinalupihan',14.8783,120.4522),('Tarlac City',15.4802,120.5979),('Genesis Baguio',16.4089,120.6006)]),
 # Google Maps: "Olongapo - Balanga", Victory Liner, 5 stops
 ('Olongapo–Balanga','Victory Liner','prov',1.25,None,[('Victory Liner Olongapo',14.8388,120.28321),('Dinalupihan',14.8783,120.4522),('Hermosa',14.8314,120.5081),('Orani',14.8006,120.5371),('Abucay',14.7335,120.5336),('Balanga',14.6761,120.5361)]),
 # Google Maps: "Clark - Dagupan", Victory Liner: Dagupan, SM Urdaneta (non-stop), then TPLEX/SCTEX to Clark
 ('Dagupan–Clark Airport via Urdaneta','Victory Liner','prov',1.3,None,[('Dagupan',16.04276,120.34393),('SM City Urdaneta',15.9761,120.5711),('Clark International Airport Terminal 2',15.19593,120.56072)]),
 # Google Maps: "Olongapo - Cabanatuan", Victory Liner, along the Olongapo–Gapan road: Dinalupihan, Lubao, San Fernando, Mexico
 ('Olongapo–Cabanatuan via San Fernando','Victory Liner','prov',1.25,None,[('Victory Liner Olongapo',14.8388,120.28321),('Dinalupihan',14.8783,120.4522),('Lubao Municipal Hall',14.92638,120.58937),('Robinsons Starmills Bus Terminal, San Fernando',15.04865,120.69977),('Mexico Public Market',15.06488,120.72052),('Cabanatuan',15.48346,120.96553)]),
 ('Floridablanca–San Fernando via Guagua','','jeep',1.2,None,[('Floridablanca town proper',14.9746,120.5277),('Guagua',14.9654,120.6336),('Bacolor',14.9966,120.6514),('San Fernando (Pampanga)',15.0278,120.6934)]),
]
for name,ref,mode,f,fare,st in MANUAL:
    if mode=='jeep':
        # jeeps stop anywhere: add a stop every ~0.8 km between the named points
        pts=[]
        for (n1,a1,b1),(n2,a2,b2) in zip(st,st[1:]):
            k=max(1,round(hav((a1,b1),(a2,b2))/0.8))
            pts+=[(n1 if j==0 else '',a1+(a2-a1)*j/k,b1+(b2-b1)*j/k) for j in range(k)]
        st=pts+[st[-1]]
    ids=[sid(('m',name,n,la),la,lo,n,0 if mode=='jeep' else 1) for n,la,lo in st]
    R.append([name,ref,mode,None,0,f,ids,fare,'manual'])
    R.append([name,ref,mode,None,0,f,ids[::-1],fare,'manual'])
# --- P2P buses that run on the Skyway or SLEX for most of the way. The planner times them at expressway speeds (p2pX in
# assets/commute.js) instead of city P2P speeds. Google Maps: ATC to Market Market 30 min at 7:30 PM, ATC to Greenhills 37 min.
FAST=['Alabang Town Center–Greenbelt 5 P2P','Alabang Town Center–Greenhills P2P','Alabang Town Center–Market Market P2P','NAIA Terminal 3–Nuvali (UBE Express)']
# --- Timetables: route -> boarding stop -> days of the week it runs (0 = Sunday) and departures as minutes after midnight.
# Alabang Town Center–Market Market: Sakay.ph route explorer (explore.sakay.ph/routes/P2P:R_5LV6571 and P2P:R_KI4PV27, read
# Dec 23, 2026), which lists the same times for Monday to Friday and for Saturday and nothing for Sunday, so we show no Sunday
# trips. Google Maps showed the last bus from Market Market at 7:30 PM where Sakay says 7:45 PM; the planner therefore has
# people at the terminal 15 minutes before the listed time (LEAD in assets/commute.js).
def hm(*ts): return [int(t.split(':')[0])*60+int(t.split(':')[1]) for t in ts]
WD,ALL=[1,2,3,4,5],[0,1,2,3,4,5,6]
NUV=hm('5:00','5:30','6:00','6:30','7:00','7:30','8:00','8:30','10:00','11:00','12:00','13:00','14:00','15:00','16:00','17:00','18:00','19:00','20:00')
SCHED={'Alabang Town Center–Market Market P2P':{
 'Alabang Town Center P2P Bus Station':{'d':[1,2,3,4,5,6],'t':hm('6:00','8:30','11:00','13:30','16:00','18:30')},
 'Market Market Transport Hub':{'d':[1,2,3,4,5,6],'t':hm('7:15','9:45','12:15','14:45','17:15','19:45')}},
 # The rest, read Dec 23, 2026. An OpenStreetMap route is listed under its own name and first stop.
 # Genesis (Sakay.ph route explorer; not checked against the operator, whose posts are on Facebook): Vista Mall Taguig–One Ayala
 # and SoMo–One Ayala on weekdays, Vista Mall Taguig–Trasierra on Saturdays, Vista Mall Taguig–Starmall Shaw one trip each way.
 # Sakay gives the SoMo bus as running to One Ayala; the OSM route ends at Trasierra, about 1 km away, and is kept as mapped.
 # HM Transport (Sakay.ph): Calamba–Market Market, daily.
 # UBE Express (its own booking site, timetable checked Dec 10, 2026): NAIA–Robinsons Santa Rosa, NAIA–PITX, NAIA–Nuvali, daily.
 'One Ayala–Sierra Valley Cainta P2P':{'One Ayala':[{'d':[1,2,3,4],'t':hm('8:00','9:00','17:30','18:30','19:30','20:00')},{'d':[5],'t':hm('8:00','9:00','17:30','18:30','19:30')}],'Sierra Valley Cainta':{'d':[1,2,3,4,5],'t':hm('5:30','6:00','6:30','7:00','16:00','16:30')}},
 'Vista Mall Taguig–One Ayala P2P':{'Vista Mall Taguig':{'d':[1,2,3,4,5],'t':[330,360,390,480,540,1065,1125]},'One Ayala':{'d':[1,2,3,4,5],'t':[990,1050,1140,1200]}},
 'Vista Mall Taguig–Trasierra Makati P2P (Saturdays)':{'Vista Mall Taguig':{'d':[6],'t':[390,450,570,660,780,870]},'Trasierra':{'d':[6],'t':[480,540,660,750,900,960]}},
 'Taguig City–Ortigas Center P2P (inbound)':{'Vista Mall Taguig':{'d':[1,2,3,4,5],'t':[390]}},
 'Taguig City–Ortigas Center P2P (outbound)':{'Starmall Shaw':{'d':[1,2,3,4,5],'t':[1080]}},
 'Bacoor (SoMo)–Makati CBD P2P (inbound)':{'SoMo':{'d':[1,2,3,4,5],'t':[330,360,420,480,1065,1125]}},
 'Bacoor (SoMo)–Makati CBD P2P (outbound)':{'Trasierra':{'d':[1,2,3,4,5],'t':[990,1050,1080,1140,1200]}},
 'Calamba City–BGC P2P (inbound)':{'SM City Calamba':{'d':[0,1,2,3,4,5,6],'t':[240,300,360,390,450,540,600,660,720,780,840,900,960,1020,1080,1140,1200]}},
 'Calamba City–BGC P2P (outbound)':{'BGC':{'d':[0,1,2,3,4,5,6],'t':[360,420,480,540,600,660,720,780,840,900,960,1020,1050,1080,1110,1140,1200,1260]}},
 'UBE Express Laguna Route (outbound)':{'NAIA Terminal 3':{'d':[0,1,2,3,4,5,6],'t':[210,270,330,405,450,510,570,630,720,810,870,930,990,1050,1140,1230]}},
 'UBE Express Laguna Route (inbound)':{'Robinsons Santa Rosa Market':{'d':[0,1,2,3,4,5,6],'t':[300,360,420,525,570,660,720,780,840,930,990,1050,1110,1170,1260,1320]}},
 'NAIA Terminal 3–PITX (UBE Express)':{'NAIA Terminal 3':{'d':[0,1,2,3,4,5,6],'t':[285,405,555,690,780,915,1065,1185]},'PITX':{'d':[0,1,2,3,4,5,6],'t':[345,480,645,840,990,1110]}},
 'NAIA Terminal 3–Nuvali (UBE Express)':{'NAIA Terminal 3':{'d':[0,1,2,3,4,5,6],'t':[240,480,840]},'Nuvali Transport Terminal':{'d':[0,1,2,3,4,5,6],'t':[360,600,960]}},
 # Read Dec 24, 2026 on Sakay.ph's route explorer (explore.sakay.ph/p2p), not checked against the operators. A list holds one entry
 # for each group of days. An entry with 'h' (first and last trip) and no 't' is a bus whose separate departures are not published or
 # could not be told apart on the page: the app keeps it within those hours and says so. With 'd' alone, only the days are known.
 'Bacoor (NoMo)–Makati CBD P2P (inbound)':{'NoMo':{'d':WD,'t':hm('6:00','7:00')}},
 'Bacoor (NoMo)–Makati CBD P2P (outbound)':{'Trasierra':{'d':WD,'t':hm('17:00','18:00')}},
 # Clark–NAIA (Genesis): the southbound page gives ranges only; the P240 evening bus leaves 8 PM Tue/Fri/Sun, 6:30 PM Wed/Thu/Sat
 'Clark–NAIA P2P (northbound)':{'NAIA Terminal 3':{'d':ALL,'t':hm('0:00','2:00','4:00','5:30','7:00','8:00','9:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00','17:00','18:00','19:30','20:30','21:30','22:30')}},
 'Clark–NAIA P2P (southbound)':{'Clark International Airport':[{'d':[0,2,5],'h':hm('0:00','20:00')},{'d':[1,3,4,6],'h':hm('0:00','18:30')}]},
 'Plaridel–North EDSA P2P (inbound)':{'Plaridel':{'d':ALL,'t':hm('4:00','5:15','6:30','7:45','9:00','10:15','11:30','12:45','14:00','15:15','16:30','17:45','19:00','20:15')}},
 'Plaridel–North EDSA P2P (outbound)':{'North EDSA':{'d':ALL,'h':hm('5:15','21:00')}},
 'Noveleta–Makati CBD P2P (inbound)':{'Puregold Noveleta':{'d':WD,'t':hm('5:15','5:45','6:00','6:45','7:45','8:45','9:45','10:45','17:45','18:15')}},
 'Noveleta–Makati CBD P2P (outbound)':{'One Ayala':{'d':WD,'h':hm('6:45','21:15')}},
 # Imus: not in the explorer; days from Spot.ph (Apr 2026), hours at One Ayala from Sakay's terminal guide (Feb 2026)
 'Imus–Makati P2P (outbound)':{'One Ayala':{'d':WD,'h':hm('7:00','22:00')}},
 'Imus–Makati P2P (inbound)':{'The District Imus':{'d':WD}},
 # San Agustin's Las Piñas bus: Sakay times it from Robinsons Las Piñas and One Ayala, OSM maps it from Pilar and Greenbelt 1
 'Greenbelt 1–Las Piñas P2P (outbound)':{'Makati City/Greenbelt 1':{'d':WD,'h':hm('6:30','19:40')}},
 'Greenbelt 1–Las Piñas P2P (inbound)':{'Las Piñas City/Pilar':{'d':WD,'h':hm('5:10','18:00')}},
 # Nuvali–Makati (N. Dela Rosa): one bus, two OSM routes. The Saturday bus to Makati ends at Glorietta 2, not Circuit
 'Nuvali–One Ayala P2P (inbound)':{'Nuvali':[{'d':WD,'t':NUV},{'d':[6],'t':hm('6:00','7:00','8:00','8:30','9:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00','17:00','18:00')}]},
 'Nuvali–Circuit Makati P2P (inbound)':{'Nuvali':{'d':WD,'t':NUV}},
 'Nuvali–One Ayala P2P (outbound)':{'One Ayala':[{'d':WD,'h':hm('7:00','19:40')},{'d':[6],'h':hm('7:30','19:20')}]},
 'Nuvali–Circuit Makati P2P (outbound)':{'Circuit Makati':[{'d':WD,'h':hm('6:20','19:40')},{'d':[6],'t':hm('7:30','8:30','9:30','10:30','11:30','12:30','13:20','14:20','15:20','15:45','16:20','17:20','18:20','19:20')}]},
 # Alabang–SoMo (Genesis), Saturdays. The page gives both groups of times the same heading; the first starts at SoMo, so we read the
 # second (an hour later each time) as the trips back
 'Alabang–Bacoor P2P':{'SoMo':{'d':[6],'t':hm('8:00','10:00','15:00','17:00')},'Alabang':{'d':[6],'t':hm('9:00','11:00','16:00','18:00')}},
 'PITX–Baguio City P2P (outbound)':{'PITX':[{'d':[0,1,2,3,4],'t':hm('4:00','5:00','6:00','6:30','7:00','8:00','10:00','12:00','22:00','23:30')},{'d':[5,6],'t':hm('5:00','6:00','7:00','8:00','9:00','10:00','11:00','12:00')}]},
 'PITX–Baguio City P2P (inbound)':{'Baguio':[{'d':WD,'t':hm('8:00','10:00','12:00','12:30','13:00','13:30','14:00','14:30','15:00','15:30')},{'d':[0,6],'t':hm('8:00','10:00','12:00','12:30','13:00','13:30','14:00','14:30','15:00','15:30','16:00')}]},
 # weekdays every 30 minutes; on weekends another bus runs to Greenbelt 1, whose times we have not read
 'Alabang Town Center–Greenbelt 5 P2P':{'Alabang Town Center P2P Bus Station':[{'d':WD,'t':list(range(330,1291,30))},{'d':[0,6]}],'Greenbelt 5':[{'d':WD,'t':list(range(390,1321,30))},{'d':[0,6]}]}}
# --- OSM routes to leave out. These two Genesis/Bataan Transit buses (ref 818) come out of osm.py as jeeps, and their stops
# run back and forth, so the planner rode them from Pasay toward Mariveles.
DROP=['Genesis: Mariveles → Pasay via Skyway, Osmeña Highway/South Superhighway, Roxas Boulevard, and EDSA',
 'Genesis and Bataan Transit: Mariveles → PITX',
 # UBE Express no longer runs these (its booking site, Dec 2026: Cubao, Robinsons Manila, Pasay, Imus and Alabang "not at the
 # moment"; thepoortraveler.net gives the dates: Alabang from Feb 1, Robinsons Manila from Mar 1, Imus from Mar 23, 2026)
 'UBE Express Robinsons Loop (southbound)','UBE Express Robinsons Loop (northbound)','UBE Express Alabang Route (outbound)','UBE Express Alabang Route (inbound)','UBE Express Imus Route (inbound)',
 # replaced by the hand-entered Vista Mall Taguig routes above
 'Taguig City–Makati CBD P2P (inbound)','Taguig City–Makati CBD P2P (outbound)',
 # replaced by the hand-entered One Ayala–Sierra Valley Cainta
 'Cainta–Makati P2P (outbound)']
# --- Fixed fares for OpenStreetMap routes that carry none. UBE Santa Rosa: P345 on UBE Express's booking site (Dec 2026).
# Sakay.ph fares, Dec 24, 2026. They look older than the 15% P2P increase of 2026 (its P110 for Alabang–Greenbelt 5 is P127 now), so the
# app says a fare in FARE_EST can be up to 15% higher.
P2P_FARES=[('Bacoor (NoMo)–Makati CBD P2P',150),('Plaridel–North EDSA P2P',90),('Noveleta–Makati CBD P2P',120),('Greenbelt 1–Las Piñas P2P',115),('Nuvali–One Ayala P2P',200),('Nuvali–Circuit Makati P2P',200),('PITX–Baguio City P2P',500)]
FARE_OSM={'UBE Express Laguna Route (outbound)': 345, 'UBE Express Laguna Route (inbound)': 345, 'Taguig City–Ortigas Center P2P (inbound)': 70, 'Taguig City–Ortigas Center P2P (outbound)': 70, 'Bacoor (SoMo)–Makati CBD P2P (inbound)': 110, 'Bacoor (SoMo)–Makati CBD P2P (outbound)': 110, 'Calamba City–BGC P2P (inbound)': 180, 'Calamba City–BGC P2P (outbound)': 180,
 **{n+' ('+w+')':f for n,f in P2P_FARES for w in ('inbound','outbound')},'Clark–NAIA P2P (northbound)':350,'Clark–NAIA P2P (southbound)':350,'Alabang–Bacoor P2P':40}
# --- Fares shown as estimates: read from Sakay.ph's route explorer on Dec 23, 2026, which gives no date and was behind the
# operator on the two fares we could compare (RRCG P110 against P127, UBE P300 against P345). Still far closer than the
# planner's distance-based guess (P19 for Vista Mall Taguig to One Ayala). P55 for the Saturday Trasierra run is from phbus.com.
FARE_EST=['One Ayala–Sierra Valley Cainta P2P', 'Vista Mall Taguig–One Ayala P2P', 'Vista Mall Taguig–Trasierra Makati P2P (Saturdays)', 'Taguig City–Ortigas Center P2P (inbound)', 'Taguig City–Ortigas Center P2P (outbound)', 'Bacoor (SoMo)–Makati CBD P2P (inbound)', 'Bacoor (SoMo)–Makati CBD P2P (outbound)', 'Calamba City–BGC P2P (inbound)', 'Calamba City–BGC P2P (outbound)',
 *[n+' ('+w+')' for n,_ in P2P_FARES for w in ('inbound','outbound')],'Clark–NAIA P2P (northbound)','Clark–NAIA P2P (southbound)','Alabang–Bacoor P2P']

# --- OSM routes mapped in one direction only, whose buses plainly run both ways (the planner also rides these in reverse).
# PITX–Olongapo City is mapped only toward PITX, so nobody could ride it from Manila to Guagua and Lubao.
# Google Maps (Dec 21): Victory Liner runs Clark–Olongapo both ways ("Clark - Subic"), and Dagupan buses run to Manila too.
REVERSE=['PITX–Olongapo City','Victory Liner: Dau → Olongapo','PITX–Dagupan']

# --- Expressway stops. Provincial buses neither pick up nor drop off on SCTEX, NLEX, SLEX, TPLEX, CALAX or STAR.
# We have no road types in our export, so each expressway is traced by a bus route that runs on it, cut to the stretch
# between its first and last interchange (our reading of the map). An OSM route stop within 300 m of a trace is marked.
# (route name, lat min, lat max, lng min, lng max)
XWAY=[
 ('Cubao–Baguio City via TPLEX (outbound)',14.68,15.175,120,122),  # NLEX, Valenzuela to the Dau toll plaza
 ('Cubao–Baguio City via TPLEX (outbound)',15.45,16.00,120,122),   # TPLEX, Tarlac to Rosario
 ('Victory Liner: Dau → Olongapo',14.83,15.16,120,122),            # SCTEX, Clark to Tipo
 ('Bus Route: Mariveles → Baguio City',14.88,15.45,120,122),       # SCTEX, Dinalupihan to Tarlac
 ('San Pedro–Calamba via SLEX (southbound)',14.21,14.36,120,122),  # SLEX, San Pedro to Calamba
 ('PITX–Santa Cruz, Laguna via Skyway, Pila (outbound)',14.21,14.36,120,122),
 ('PITX–Balayan via CALAX (outbound)',14.22,14.33,120.985,121.08), # CALAX, Silang to Mamplasan
 ('PITX–Batangas City via Skyway (outbound)',13.79,14.08,120,122), # STAR, Santo Tomas to Batangas
]
O=json.load(open(osm_path))
OS=O['stops'];traces=[]
for nm,la0,la1,lo0,lo1 in XWAY:
    r=[r for r in O['routes'] if r[0]==nm]
    if not r: print('no route',nm);continue
    traces.append([OS[i][:2] for i in r[0][6] if la0<=OS[i][0]<=la1 and lo0<=OS[i][1]<=lo1])
def segd(p,a,b):
    # distance in km from p to segment ab (flat earth is fine at this scale)
    k=111.32;c=math.cos(math.radians(p[0]))
    ax,ay=(a[1]-p[1])*k*c,(a[0]-p[0])*k;bx,by=(b[1]-p[1])*k*c,(b[0]-p[0])*k
    dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,-(ax*dx+ay*dy)/L))
    return math.hypot(ax+t*dx,ay+t*dy)
xw=[]
for i,st in enumerate(OS):
    if len(st)>3 and st[3]: continue   # terminals stay usable
    p=st[:2]
    if any(min(t[0][0],t[-1][0])-0.01<=p[0]<=max(t[0][0],t[-1][0])+0.01 and any(segd(p,a,b)<0.3 for a,b in zip(t,t[1:])) for t in traces if len(t)>1): xw.append(i)
print(len(xw),'expressway stops')
# the expressway hops (xseg, xseg_osm) come from tools/commute/xseg.py: run it again after this script
json.dump({'src':'BGC Bus from OpenStreetMap contributors (ODbL); other routes typed in from Google Maps transit directions, Dec 2026','stops':S,'routes':R,'xway':xw,'drop':DROP,'rev':REVERSE,'fast':FAST,'sched':SCHED,'fare_osm':FARE_OSM,'fare_est':FARE_EST},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'stops',len(R),'routes',[r[0] for r in R])
