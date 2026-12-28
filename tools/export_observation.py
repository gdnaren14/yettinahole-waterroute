"""Extend the archived observation KMZ without inventing alignments."""
from pathlib import Path
import json,zipfile,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]; E=R/'evidence'; O=R/'outputs'
ns='http://www.opengis.net/kml/2.2'; ET.register_namespace('',ns)
def add(p,k,v=None,**attrs):
    e=ET.SubElement(p,'{'+ns+'}'+k,attrs)
    if v is not None:e.text=str(v)
    return e
def coords(points):return ' '.join(f'{x},{y},0' for x,y,*_ in points)
def geom(p,g):
    t,c=g['type'],g['coordinates']
    if t=='Point':add(add(p,'Point'),'coordinates',coords([c]))
    elif t=='LineString':
        q=add(p,'LineString');add(q,'tessellate',1);add(q,'coordinates',coords(c))
    elif t=='Polygon':
        q=add(p,'Polygon');add(q,'tessellate',1)
        for i,ring in enumerate(c):add(add(add(q,'outerBoundaryIs' if i==0 else 'innerBoundaryIs'),'LinearRing'),'coordinates',coords(ring))
    else:raise ValueError(t)
with zipfile.ZipFile(E/'outputs/YET_V1_0G.kmz') as z:
    root=ET.fromstring(z.read('doc.kml'));doc=root.find('{'+ns+'}Document')
    doc.find('{'+ns+'}name').text='WR-V1.0B | Tiptur historical observation GIS'
    doc.find('{'+ns+'}description').text='No approved feeder, chainage, intake, surveyed levels or beneficiary membership. OSM reconnaissance; Copernicus Sentinel data 2025. No synthetic route.'
    for f,label,color in [('waterbodies','OSM waterbodies (not beneficiary schedule)','ffffbb7c'),('drainage','OSM drainage','ffffb854'),('roads','OSM roads','ffbcc8c9'),('railways','OSM railways','ffffa7d6'),('crossings','Geometry-only crossings — not confirmed structures','ff6c78ff')]:
        s=add(doc,'Style',id=f);ls=add(s,'LineStyle');add(ls,'color',color);add(ls,'width',2);add(add(s,'PolyStyle'),'color','337cbbff')
        folder=add(doc,'Folder');add(folder,'name',label);add(folder,'visibility',0)
        for x in json.loads((E/'data'/f'{f}.geojson').read_text())['features']:
            p=x['properties'];pm=add(folder,'Placemark');add(pm,'name',p.get('name') or p.get('osm_id') or label);add(pm,'visibility',0);add(pm,'description',json.dumps(p,ensure_ascii=False));add(pm,'styleUrl','#'+f);geom(pm,x['geometry'])
    with zipfile.ZipFile(O/'WR_V1_0B_Observation.kmz','w',zipfile.ZIP_DEFLATED) as out:
        out.writestr('doc.kml',ET.tostring(root,encoding='utf-8',xml_declaration=True))
        for n in ['dry.png','wet.png']:out.writestr(n,z.read(n))
# portable QGIS collection with only the required layers
with zipfile.ZipFile(O/'WR_V1_0B_QGIS.zip','w',zipfile.ZIP_DEFLATED) as z:
    files=[R/'qgis/WR_V1_0B.qgz',E/'README.md']
    files += [E/'data'/f'{n}.tif' for n in ['dry_visual','wet_visual','surface_dem_30m']]
    files += [E/'outputs'/f'{n}.tif' for n in ['dry_ndwi','wet_ndwi','dry_water_mask','wet_water_mask','water_change','local_d8_accumulation']]
    files += [E/'data'/f'{n}.geojson' for n in ['waterbodies','canals','drainage','crossings','roads','railways','references']]
    files += [E/'outputs/water_candidates.geojson']
    for p in files:z.write(p,p.relative_to(R))
print('KMZ and portable QGIS archived')
