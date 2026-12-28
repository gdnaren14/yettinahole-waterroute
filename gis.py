"""Read archived evidence, never treat it as an approved feeder alignment."""
from pathlib import Path
import base64, html, json, zipfile, io
import xml.etree.ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parent
E=ROOT/'evidence'
NS={'k':'http://www.opengis.net/kml/2.2'}
LAYER_SPECS={
 'water':('outputs/water_candidates.geojson','Satellite water candidates','#38d5ef',True),
 'canals':('data/canals.geojson','OSM canals (unverified feeder)','#ffb84b',True),
 'lakes':('data/waterbodies.geojson','OSM waterbodies','#7cbbff',False),
 'drainage':('data/drainage.geojson','OSM drainage','#54b8ff',False),
 'roads':('data/roads.geojson','OSM roads','#c9c8bc',False),
 'rail':('data/railways.geojson','OSM railways','#d6a7ff',False),
 'crossings':('data/crossings.geojson','Geometry-only crossings','#ff786c',False),
 'refs':('data/references.geojson','Reference points (not inlets)','#fff08b',True),
}
SCENES={'wet':'2025-11-01','dry':'2025-03-31'}
def collection(rel):
    return json.loads((E/rel).read_text())
def payload(scene):
    if scene not in SCENES: raise ValueError('Unknown scene')
    with zipfile.ZipFile(E/'outputs/YET_V1_0G.kmz') as z:
        root=ET.fromstring(z.read('doc.kml'))
        overlay=next(o for o in root.findall('.//k:GroundOverlay',NS) if SCENES[scene] in o.find('k:name',NS).text)
        box={k:float(overlay.find('k:LatLonBox/k:'+k,NS).text) for k in ('north','south','east','west')}
        im=Image.open(io.BytesIO(z.read(scene+'.png'))).convert('RGB'); im.thumbnail((1400,1400))
        buf=io.BytesIO();im.save(buf,format='JPEG',quality=88)
    layers=[]
    for key,(path,label,color,on) in LAYER_SPECS.items():
        fs=collection(path)['features']
        if key=='water':fs=[f for f in fs if f['properties']['scene']==scene]
        # only vetted geometry and escaped display properties are passed to browser.
        clean=[]
        for f in fs:
            p=f['properties']; name=p.get('name') or (f"Spectral patch {p['patch_id']}" if key=='water' else label)
            clean.append({'type':'Feature','geometry':f['geometry'],'properties':{'name':html.escape(str(name)), 'status':html.escape(str(p.get('status','RECONNAISSANCE')))}})
        layers.append(dict(id=key,label=label,color=color,on=on,data={'type':'FeatureCollection','features':clean}))
    return dict(date=SCENES[scene],bounds=box,imagery='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode(),layers=layers)
def viewer_html(scene='wet', offline=False):
    p=payload(scene)
    p['offline']=bool(offline)
    raw=json.dumps(p,separators=(',',':'),ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return (ROOT/'frontend/globe.html').read_text().replace('__PAYLOAD__',raw)
