import json
import csv
import sys
# "stop_id","stop_code","stop_name","stop_desc","stop_lat","stop_lon","location_type","parent_station","wheelchair_boarding","platform_code","level_id"
#"de:06413:8041:2:2","","Offenbach (Main)-Rumpenheim Kurhessenplatz","NRumpenheim","50.129675000000","8.797545000000",0,,0,"","2"

#"SeqNo";"Type";"DHID";"Parent";"Name";"Latitude";"Longitude";"MunicipalityCode";"Municipality";"DistrictCode";"District";"Description";"Authority";"DelfiName";"THID";"TariffProvider";"LastOperationDate";"SEV"
#"0";"Q";"de:07334:1723:3:311";"de:07334:1723:3";"B>RWRT";"49,038597";"8,291136";"00000000";"-";"-";"-";"";"NVBW";"-";"-";"-";"";"nein"
def gerfloat(gf):
  return float(gf.replace(',','.'))

existing = {}
stopstxt = sys.argv[1]
rail_only = len(sys.argv) < 3
with open(stopstxt, mode ='r') as csvfile:
  stops = csv.DictReader(csvfile)
  for line in stops:
      existing[line['stop_id']] = line

  with open('/mnt/lfs3/traines-stc/mirror/hafas-ibnr-zhv-gtfs-osm-matching/full.ndjson') as f:
    for line in f:
      s = json.loads(line)
      if not s['id'] in existing and (not rail_only or len(s['id']) == 7 and s['id'].startswith('8')):
        existing[s['id']] = {'stop_id': s['id'], 'stop_code':'', 'stop_name': s['name'], 'stop_desc': '', 'stop_lat': s['location']['latitude'], 'stop_lon': s['location']['longitude'], 'location_type': 0, 'parent_station': s['station']['id'] if 'station' in s else '', 'wheelchair_boarding': 0, 'platform_code': '', 'level_id': ''}

  if not rail_only:
    with open(sys.argv[2], mode ='r', encoding='utf-8-sig') as zhvfile:
      zhv = csv.DictReader(zhvfile, delimiter=';')
      i = 0
      for s in zhv:
        if not s['DHID'] in existing:
          existing[s['DHID']] = {'stop_id': s['DHID'], 'stop_code':'', 'stop_name': '', 'stop_desc': '', 'stop_lat': gerfloat(s['Latitude']), 'stop_lon': gerfloat(s['Longitude']), 'location_type': 0, 'parent_station': s['Parent'], 'wheelchair_boarding': 0, 'platform_code': '', 'level_id': ''} 
          i+=1
          #print(s['Parent'])
          #if i > 270000:
          #  break
      print(i)
  
  #VERSION	STOP_NR	STOP_TYPE	STOP_NAME	STOP_NAME_WITHOUT_LOCALITY	STOP_SHORTNAME	STOP_POS_X	STOP_POS_Y	PLACE	OCC	FARE_ZONE1_NR	FARE_ZONE2_NR	FARE_ZONE3_NR	FARE_ZONE4_NR	FARE_ZONE5_NR	FARE_ZONE6_NR	GLOBAL_ID	VALID_FROM	VALID_TO	PLACE_ID	GIS_MOT_FLAG	IS_CENTRAL_STOP	IS_RESPONSIBLE_STOP	INTERCHANGE_TYPE	INTERCHANGE_QUALITY
  #57	77	0	Dortmund Oberdelle	Oberdelle	ObDel	7.3228685	51.5160517	Dortmund	5913000	374	-1	-1	-1	-1	-1	de:05913:77	19781001	25001231	c5e35586-2e68-4b9d-b9fd-6c86135feeda	0	0	0	2	0
  
    with open(sys.argv[3], mode ='r', encoding='iso-8859-1') as vrrfile:
      vrr = csv.DictReader(vrrfile, delimiter=';')
      i = 0
      for s in vrr:
        if not s['STOP_NR']+'_' in existing:
          existing[s['STOP_NR']+'_'] = {'stop_id': s['STOP_NR']+'_', 'stop_code':'', 'stop_name': '', 'stop_desc': '', 'stop_lat': s['STOP_POS_Y'], 'stop_lon': s['STOP_POS_X'], 'location_type': 0, 'parent_station': '', 'wheelchair_boarding': 0, 'platform_code': '', 'level_id': ''}
          i+=1
        if not s['GLOBAL_ID'] in existing:
          existing[s['GLOBAL_ID']] = {'stop_id': s['GLOBAL_ID'], 'stop_code':'', 'stop_name': '', 'stop_desc': '', 'stop_lat': s['STOP_POS_Y'], 'stop_lon': s['STOP_POS_X'], 'location_type': 0, 'parent_station': '', 'wheelchair_boarding': 0, 'platform_code': '', 'level_id': ''}
  
   
      print(i)

for s in existing.values():
  if s['parent_station'] == s['stop_id']:
    s['parent_station'] = ''

with open(stopstxt, 'w') as csvfile:
  writer = csv.DictWriter(csvfile, delimiter=',', fieldnames=["stop_id","stop_code","stop_name","stop_desc","stop_lat","stop_lon","location_type","parent_station","wheelchair_boarding","platform_code","level_id"],
                            quotechar='"', quoting=csv.QUOTE_ALL)
  writer.writeheader()      
  for s in existing:    
    writer.writerow(existing[s])
