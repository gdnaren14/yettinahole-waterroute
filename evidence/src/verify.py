from pathlib import Path
import csv,json,zipfile,xml.etree.ElementTree as ET
from osgeo import gdal
import numpy as np
R=Path(__file__).resolve().parents[1]
def ds(p):return gdal.Open(str(R/p))
features=json.loads((R/'outputs/water_candidates.geojson').read_text())['features']
rows=list(csv.DictReader((R/'outputs/water_area.csv').open()))
for scene,expected in [('dry',7811),('wet',17404)]:
 item=json.loads((R/f'data/{scene}_item.json').read_text());assert item['properties']['earthsearch:boa_offset_applied'] is True
 a=ds(f'data/{scene}_green.tif')
 for f in [f'data/{scene}_nir.tif',f'data/{scene}_scl.tif',f'outputs/{scene}_water_mask.tif']:
  b=ds(f);assert (a.RasterXSize,a.RasterYSize,a.GetGeoTransform(),a.GetProjection())==(b.RasterXSize,b.RasterYSize,b.GetGeoTransform(),b.GetProjection())
 m=ds(f'outputs/{scene}_water_mask.tif').ReadAsArray();n=int((m==1).sum());assert n==expected
 assert sum(f['properties']['area_m2'] for f in features if f['properties']['scene']==scene)==n*100
 print('PASS',scene,'aligned rasters, mask and polygon areas',n,'pixels')
for scene,ha in [('dry',7.19),('wet',12.40)]:
 r=next(r for r in rows if r['scene']==scene and r['reference']=='Kaidala Lake' and r['radius_m']=='500');assert float(r['candidate_water_ha'])==ha
print('PASS Kaidala 500m screening metrics')
with zipfile.ZipFile(R/'outputs/YET_V1_0G.kmz') as z:
 assert z.testzip() is None
 root=ET.fromstring(z.read('doc.kml'));ns={'k':'http://www.opengis.net/kml/2.2'}
 assert len(root.findall('.//k:Polygon',ns))==210
 assert len(root.findall('.//k:GroundOverlay',ns))==2
 for v in root.findall('.//k:GroundOverlay/k:Icon/k:href',ns):assert v.text in z.namelist()
 print('PASS KMZ XML, 210 candidate polygons, two image overlays, ZIP CRC')
assert all('NOT_IDENTIFIED_LAKE' in f['properties']['status'] for f in features)
print('PASS candidate status labels; no official feeder claimed')
