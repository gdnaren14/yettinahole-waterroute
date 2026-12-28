"""Export observed water candidates, referenced features and actual Sentinel imagery."""
from pathlib import Path
import json,zipfile,tempfile
import xml.etree.ElementTree as ET
from osgeo import gdal
R=Path(__file__).resolve().parents[1]; D=R/'data'; O=R/'outputs'
ns='http://www.opengis.net/kml/2.2';ET.register_namespace('',ns)
def add(parent,tag,t=None,**attrs):
 e=ET.SubElement(parent,'{'+ns+'}'+tag,attrs)
 if t is not None:e.text=str(t)
 return e
def coords(v):return ' '.join(f'{x},{y},0' for x,y,*_ in v)
def geom(parent,g):
 typ=g['type']; c=g['coordinates']
 if typ=='Point':add(add(parent,'Point'),'coordinates',coords([c]))
 elif typ=='LineString':add(add(parent,'LineString'),'coordinates',coords(c))
 elif typ=='Polygon':
  p=add(parent,'Polygon');add(p,'tessellate','1')
  for i,ring in enumerate(c):add(add(add(p,'outerBoundaryIs' if i==0 else 'innerBoundaryIs'),'LinearRing'),'coordinates',coords(ring))
 else:raise ValueError(typ)
root=ET.Element('{'+ns+'}kml');doc=add(root,'Document');add(doc,'name','YET-V1.0G — satellite reconnaissance');add(doc,'description','Observed water candidates; no confirmed feeder, gate or lake boundary. Sentinel-2 / Copernicus; canals © OpenStreetMap contributors.')
for k,color,poly in [('dry','ff00d5ff','6600d5ff'),('wet','ffffdd00','66ffdd00'),('canal','ff00a5ff','00000000')]:
 s=add(doc,'Style',id=k);ls=add(s,'LineStyle');add(ls,'color',color);add(ls,'width',2);add(add(s,'PolyStyle'),'color',poly)
def folder(name,features,style,visible=1):
 f=add(doc,'Folder');add(f,'name',name);add(f,'visibility',visible)
 for x in features:
  p=x['properties'];pm=add(f,'Placemark');add(pm,'name',p.get('name') or f"Water candidate {p.get('patch_id',p.get('osm_id',''))}");add(pm,'description',json.dumps(p,ensure_ascii=False));add(pm,'visibility',visible)
  if style:add(pm,'styleUrl','#'+style)
  geom(pm,x['geometry'])
features=json.loads((O/'water_candidates.geojson').read_text())['features']
for k in ['dry','wet']:folder(k+' spectral water candidates',[f for f in features if f['properties']['scene']==k],k,int(k=='wet'))
for filename,label,sty in [('canals','OSM mapped canals — not confirmed feeder','canal'),('references','Published reference points — not inlets',None)]:
 folder(label,json.loads((D/(filename+'.geojson')).read_text())['features'],sty)
with tempfile.TemporaryDirectory() as t:
 with zipfile.ZipFile(O/'YET_V1_0G.kmz','w',zipfile.ZIP_DEFLATED) as z:
  for k,date in [('dry','2025-03-31'),('wet','2025-11-01')]:
   ds=gdal.Warp('',str(D/(k+'_visual.tif')),format='MEM',dstSRS='EPSG:4326',resampleAlg='bilinear',dstAlpha=True)
   gt=ds.GetGeoTransform(); p=Path(t)/(k+'.png');gdal.Translate(str(p),ds,format='PNG')
   o=add(doc,'GroundOverlay');add(o,'name','Sentinel-2 true colour '+date);add(o,'visibility',int(k=='wet'));add(o,'drawOrder',0);add(add(o,'Icon'),'href',k+'.png')
   box=add(o,'LatLonBox')
   for key,val in [('north',gt[3]),('south',gt[3]+gt[5]*ds.RasterYSize),('east',gt[0]+gt[1]*ds.RasterXSize),('west',gt[0])]:add(box,key,val)
   ds=None;z.write(p,k+'.png')
  z.writestr('doc.kml',ET.tostring(root,encoding='utf-8',xml_declaration=True))
print('KMZ exported')
