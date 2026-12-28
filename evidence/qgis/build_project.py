from pathlib import Path
from qgis.core import *
from qgis.PyQt.QtGui import QColor
R=Path(__file__).resolve().parents[1];a=QgsApplication([],False);a.initQgis();p=QgsProject.instance();p.setTitle('YET-V1.0G | Historical observations, NOT feeder alignment');p.setCrs(QgsCoordinateReferenceSystem('EPSG:32643'));p.setFilePathStorage(Qgis.FilePathType.Relative)
for folder,n in [('data','dry_visual'),('data','wet_visual'),('data','surface_dem_30m'),('outputs','dry_ndwi'),('outputs','wet_ndwi'),('outputs','dry_water_mask'),('outputs','wet_water_mask'),('outputs','water_change'),('outputs','local_d8_accumulation')]:
 l=QgsRasterLayer(str(R/folder/(n+'.tif')),n);assert l.isValid(),n;p.addMapLayer(l);p.layerTreeRoot().findLayer(l.id()).setItemVisibilityChecked(n=='wet_visual')
for folder,n,col in [('data','waterbodies','#6dd5ed'),('outputs','water_candidates','#20cbef'),('data','canals','#ffb332'),('data','drainage','#4ca7ff'),('data','crossings','#f58a45'),('data','references','#fff435')]:
 l=QgsVectorLayer(str(R/folder/(n+'.geojson')),n,'ogr');assert l.isValid(),n
 l.renderer().symbol().setColor(QColor(col));p.addMapLayer(l);p.layerTreeRoot().findLayer(l.id()).setItemVisibilityChecked(n in ['canals','references'])
 if n=='references':
  s=QgsPalLayerSettings();s.fieldName='name';l.setLabeling(QgsVectorLayerSimpleLabeling(s));l.setLabelsEnabled(True)
tr=QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'),p.crs(),p)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(tr.transformBoundingBox(QgsRectangle(76.51,13.195,76.572,13.25)),p.crs()))
f=R/'qgis/YET_V1_0G.qgz';assert p.write(str(f));p.clear();assert p.read(str(f));assert len(p.mapLayers())==15 and all(l.isValid() for l in p.mapLayers().values());print('PASS QGIS reopened 15 valid layers')
