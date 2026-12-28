"""Fetch cropped, aligned Sentinel-2 COGs using stored STAC scene metadata."""
from pathlib import Path
from osgeo import gdal,osr
import json,math,concurrent.futures
R=Path(__file__).resolve().parents[1];D=R/'data'
gdal.UseExceptions()
gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','30');gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR');gdal.SetConfigOption('GDAL_HTTP_MAX_RETRY','1')
wgs=osr.SpatialReference();wgs.ImportFromEPSG(4326);wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
utm=osr.SpatialReference();utm.ImportFromEPSG(32643);utm.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr=osr.CoordinateTransformation(wgs,utm)
corners=[tr.TransformPoint(x,y) for x in (76.46,76.58) for y in (13.19,13.27)]
bounds=[math.floor(min(p[0] for p in corners)/10)*10,math.floor(min(p[1] for p in corners)/10)*10,math.ceil(max(p[0] for p in corners)/10)*10,math.ceil(max(p[1] for p in corners)/10)*10]
def task(j):
 n,k=j;item=json.loads((D/(n+'_item.json')).read_text());url=item['assets'][k]['href'];p=D/f'{n}_{k}.tif'
 gdal.Warp(str(p),'/vsicurl/'+url,format='GTiff',dstSRS='EPSG:32643',outputBounds=bounds,xRes=10,yRes=10,resampleAlg='near',creationOptions=['COMPRESS=DEFLATE','TILED=YES'],dstNodata=0)
 d=gdal.Open(str(p));assert d and d.RasterXSize>0
 print(n,k,d.RasterXSize,d.RasterYSize,p.stat().st_size,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(task,[(n,k) for n in ('dry','wet') for k in ('green','nir','scl','visual')]))
(D/'raster_grid.json').write_text(json.dumps({'crs':'EPSG:32643','bounds':bounds,'pixel_m':10,'wgs84_query_bbox':[76.46,13.19,76.58,13.27],'resample':'nearest','source':'Sentinel-2 L2A Earth Search'},indent=2))
