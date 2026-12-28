from pathlib import Path
import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from waterroute.demo import run
O=Path(__file__).resolve().parent/'outputs';O.mkdir(exist_ok=True)
g,rows,s=run()
with (O/'route_chainage.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(O/'summary.json').write_text(json.dumps(s,indent=2))
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
im=ax[0].imshow(g.dem,origin='lower',extent=(-15,1515,-15,915),cmap='terrain');fig.colorbar(im,ax=ax[0],label='Synthetic elevation (m)')
r,c=np.where(g.blocked);ax[0].scatter(c*30,r*30,c='#555555',s=6,label='Excluded cells')
r,c=np.where(g.roads);ax[0].scatter(c*30,r*30,c='#e7af23',s=7,label='Road cells')
r,c=np.where(g.catchment_km2>=1);ax[0].scatter(c*30,r*30,c='#2865c9',s=7,label='Drainage candidates')
ax[0].plot([x['x_local_m'] for x in rows],[x['y_local_m'] for x in rows],color='#e9323e',lw=2.6,label='Optimized local route')
ax[0].set(xlabel='Local X (m)',ylabel='Local Y (m)',title='Restricted raster path');ax[0].legend(fontsize=7,loc='lower right')
for key,lab,col in [('ground_m','Terrain','#89643c'),('bed_m','Canal bed','#555555'),('wse_m','Nominal water surface','#247ec1')]:
 ax[1].plot([x['chainage_m'] for x in rows],[x[key] for x in rows],label=lab,color=col)
ax[1].set(xlabel='Chainage (m)',ylabel='Synthetic elevation (m)',title='Longitudinal screening profile');ax[1].legend(fontsize=8)
fig.suptitle('WaterRoute V1.0A • SYNTHETIC terrain — not Karadi or Kaidala',fontsize=14,fontweight='bold')
fig.savefig(O/'WaterRoute_V1_0A_Preview.png',dpi=150);plt.close(fig)
print(json.dumps(s,indent=2))
