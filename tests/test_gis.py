import unittest,zipfile,json,xml.etree.ElementTree as ET
from gis import ROOT,E,LAYER_SPECS,collection,payload,viewer_html
from streamlit.testing.v1 import AppTest
class TestGIS(unittest.TestCase):
    def test_scene_and_provenance(self):
        for scene,n in [('dry',111),('wet',99)]:
            p=payload(scene)
            self.assertEqual(len(p['layers'][0]['data']['features']),n)
            self.assertTrue(p['imagery'].startswith('data:image/jpeg;base64,'))
            b=p['bounds'];self.assertLess(b['west'],b['east']);self.assertLess(b['south'],b['north'])
            self.assertTrue(all('coordinates' in f['geometry'] for l in p['layers'] for f in l['data']['features']))
    def test_invalid_scene(self):
        with self.assertRaises(ValueError):payload('bad')
    def test_frontend(self):
        html=viewer_html('wet',True)
        self.assertNotIn('__PAYLOAD__',html)
        self.assertIn('"offline":true',html)
        self.assertIn('2D fallback',html)
        self.assertIn('EllipsoidTerrainProvider',html)
    def test_kmz(self):
        with zipfile.ZipFile(ROOT/'outputs/WR_V1_0B_Observation.kmz') as z:
            self.assertIsNone(z.testzip());self.assertEqual(set(z.namelist()),{'doc.kml','dry.png','wet.png'})
            r=ET.fromstring(z.read('doc.kml'));n={'k':'http://www.opengis.net/kml/2.2'}
            self.assertEqual(len(r.findall('.//k:GroundOverlay',n)),2)
            self.assertEqual(len(r.findall('.//k:Placemark',n)),sum(len(collection(v[0])['features']) for v in LAYER_SPECS.values()))
            self.assertNotIn('synthetic local route',z.read('doc.kml').decode().lower())
    def test_qgis_archive(self):
        with zipfile.ZipFile(ROOT/'outputs/WR_V1_0B_QGIS.zip') as z:
            self.assertIsNone(z.testzip());self.assertIn('qgis/WR_V1_0B.qgz',z.namelist())
            self.assertEqual(len([n for n in z.namelist() if n.endswith(('.tif','.geojson'))]),17)
    def test_streamlit_pages(self):
        a=AppTest.from_file(str(ROOT/'app.py'),default_timeout=35).run()
        self.assertFalse(a.exception)
        for page in ['Synthetic simulator','Terrain & water evidence','Exports & evidence status','Observation globe']:
            a.sidebar.radio[0].set_value(page).run()
            self.assertFalse(a.exception, page)
        a.sidebar.checkbox[0].check().run()
        self.assertFalse(a.exception)
if __name__=='__main__':unittest.main()
