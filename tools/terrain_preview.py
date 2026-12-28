from pathlib import Path
from osgeo import gdal
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1]
d=gdal.Open(str(R/'evidence/data/surface_dem_30m.tif')); a=d.ReadAsArray().astype(float); band=d.GetRasterBand(1); nodata=band.GetNoDataValue()
if nodata is not None:a[a==nodata]=np.nan
a[~np.isfinite(a)]=np.nan
g=d.GetGeoTransform();ext=[g[0],g[0]+d.RasterXSize*g[1],g[3]+d.RasterYSize*g[5],g[3]]
fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
im=ax.imshow(a,extent=ext,cmap='terrain');fig.colorbar(im,ax=ax,label='Surface elevation (m)');ax.set(title='Tiptur area | archived Copernicus GLO-30 DSM',xlabel='UTM easting (m)',ylabel='UTM northing (m)');ax.ticklabel_format(style='plain',useOffset=False);fig.savefig(R/'outputs/terrain.png',dpi=150);plt.close(fig)
print('DSM valid range',np.nanmin(a),np.nanmax(a),'m')
