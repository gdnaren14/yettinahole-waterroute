from pathlib import Path
import json
from osgeo import gdal
R=Path(__file__).resolve().parents[1];d=R/'data'
bounds=json.loads((d/'raster_grid.json').read_text())['bounds']
url='https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N13_00_E076_00_DEM/Copernicus_DSM_COG_10_N13_00_E076_00_DEM.tif'
gdal.UseExceptions()
gdal.Warp(str(d/'surface_dem_30m.tif'),'/vsicurl/'+url,dstSRS='EPSG:32643',outputBounds=bounds,xRes=30,yRes=30,resampleAlg='bilinear',dstNodata=-9999,creationOptions=['COMPRESS=DEFLATE'])
