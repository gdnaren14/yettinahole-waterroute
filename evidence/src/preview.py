from pathlib import Path
import numpy as np,json
from osgeo import gdal,osr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
R=Path(__file__).resolve().parents[1];D=R/'data';O=R/'outputs'
w=osr.SpatialReference();w.ImportFromEPSG(4326);w.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
u=osr.SpatialReference();u.ImportFromEPSG(32643);u.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr=osr.CoordinateTransformation(w,u)
x,y=tr.TransformPoint(76.5466666667,13.2108333333)[:2]
fig,axs=plt.subplots(1,2,figsize=(12,6),layout='constrained')
fig.suptitle('Kaidala | Sentinel-2 historical water observations',fontsize=18,fontweight='bold')
for ax,n,date in zip(axs,['dry','wet'],['31 March 2025','1 November 2025']):
 ds=gdal.Open(str(D/(n+'_visual.tif')));a=ds.ReadAsArray();gt=ds.GetGeoTransform();ext=(gt[0],gt[0]+ds.RasterXSize*gt[1],gt[3]+ds.RasterYSize*gt[5],gt[3]);ax.imshow(np.moveaxis(a,0,-1),extent=ext)
 m=gdal.Open(str(O/(n+'_water_mask.tif'))).ReadAsArray();overlay=np.zeros((*m.shape,4));overlay[m==1]=[.05,.85,1,.55];ax.imshow(overlay,extent=ext,interpolation='nearest')
 ax.scatter(x,y,c='#ffcf36',s=70,marker='+',linewidths=2,label='Published lake reference');ax.add_patch(Circle((x,y),500,fill=False,edgecolor='#fff0a3',linestyle='--',linewidth=1.5));ax.set(xlim=(x-900,x+900),ylim=(y-900,y+900),title=date,xlabel='UTM easting (m)',ylabel='UTM northing (m)');ax.ticklabel_format(style='plain',useOffset=False)
 ax.text(.02,.02,'Cyan: spectral water candidate\nDashed: 500 m assessment radius',transform=ax.transAxes,color='white',fontsize=9,bbox={'facecolor':'black','alpha':.6,'pad':5})
fig.savefig(R/'docs/YET_V1_0G_Satellite.png',dpi=150);plt.close(fig)
