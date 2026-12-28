from pathlib import Path
from dataclasses import replace
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from waterroute.demo import run
from waterroute.cost import Params
from gis import E, ROOT, viewer_html, LAYER_SPECS, collection
st.set_page_config(page_title='WaterRoute | Cloud GIS',layout='wide',page_icon='🌊')
st.sidebar.title('WaterRoute')
st.sidebar.caption('WR-V1.0B • Cloud GIS')
page=st.sidebar.radio('Workspace',['Observation globe','Synthetic simulator','Terrain & water evidence','Exports & evidence status'])
st.sidebar.warning('Official feeder alignment and hydraulic levels remain unverified.')
@st.cache_data
def cached_html(scene,offline): return viewer_html(scene,offline)
@st.cache_data
def counts():return {k:len(collection(v[0])['features']) for k,v in LAYER_SPECS.items()}
if page=='Observation globe':
    st.title('Tiptur water network')
    st.caption('Karadi–Kaidala study • historical geographical observations, not an approved feeder')
    scene=st.sidebar.radio('Sentinel-2 scene',['wet','dry'],format_func=lambda s:{'wet':'01 Nov 2025','dry':'31 Mar 2025'}[s])
    offline=st.sidebar.checkbox('Force 2D fallback',False)
    a,b,c,d=st.columns(4);n=counts()
    a.metric('Mapped canal ways',n['canals']);b.metric('Mapped waterbodies',n['lakes']);c.metric('Crossing candidates',n['crossings']);d.metric('Official route','Unverified')
    st.iframe(cached_html(scene,offline),height=630)
    st.caption('3D uses CesiumJS on an ellipsoid with the archived Sentinel image, no global terrain service. If WebGL/CDN fails, 2D remains usable.')
elif page=='Synthetic simulator':
    st.title('WaterRoute · synthetic screening')
    st.warning('LOCAL XY ONLY — not Karadi, Kaidala or an actual route. No geographical export.')
    q=st.sidebar.slider('Illustrative inflow (m³/s)',.1,1.5,.6,.1)
    slope=st.sidebar.slider('Illustrative bed slope (m/km)',.2,1.,.5,.1)/1000
    cut=st.sidebar.slider('Illustrative max cut (m)',1.,6.,4.,.5)
    try:g,rows,s=run(replace(Params(),flow_m3s=q,slope=slope,max_cut_m=cut))
    except ValueError as exc:st.error(str(exc));st.stop()
    a,b,c=st.columns(3);a.metric('Route length',f"{s['length_m']/1000:.2f} km");b.metric('Cost proxy',f"{s['cost_proxy']:,.0f} units");c.metric('Terminal flow',f"{s['terminal_flow_m3s']:.4f} m³/s")
    if not s['tail_screen_pass']:st.error('Terminal water-level screening failed.')
    df=pd.DataFrame(rows)
    fig,ax=plt.subplots(1,2,figsize=(12,4),layout='constrained')
    ax[0].imshow(g.dem,origin='lower',cmap='terrain',extent=(-15,1515,-15,915));r,c=g.blocked.nonzero();ax[0].scatter(c*30,r*30,c='gray',s=6,label='Excluded');ax[0].plot(df.x_local_m,df.y_local_m,'r-',label='Synthetic local route');ax[0].set(xlabel='Local X (m)',ylabel='Local Y (m)');ax[0].legend()
    for k in ['ground_m','bed_m','wse_m']:ax[1].plot(df.chainage_m,df[k],label=k)
    ax[1].legend();ax[1].set(xlabel='Chainage (m)',ylabel='Synthetic elevation (m)')
    st.pyplot(fig);plt.close(fig);st.dataframe(df,hide_index=True)
    st.download_button('Download synthetic chainage CSV',df.to_csv(index=False),'synthetic_local_chainage.csv','text/csv')
elif page=='Terrain & water evidence':
    st.title('Historical terrain and water evidence')
    st.info('Copernicus GLO-30 surface elevation is not a surveyed canal bed. Satellite spectral patches are not individual beneficiary tanks.')
    st.image(str(ROOT/'outputs/terrain.png'),caption='Archived real DSM; no proposed canal')
    df=pd.read_csv(E/'outputs/water_area.csv')
    ref=st.selectbox('Reference',sorted(df.reference.unique()));st.dataframe(df[df.reference==ref],hide_index=True)
    st.image(str(E/'docs/YET_V1_0G_Satellite.png'),caption='Historical Sentinel-2 reconnaissance')
else:
    st.title('GIS downloads and verification')
    st.warning('Geographical exports contain reconnaissance only; synthetic routes are never exported as geographic features.')
    st.download_button('Google Earth Pro • KMZ',(ROOT/'outputs/WR_V1_0B_Observation.kmz').read_bytes(),'WR_V1_0B_Observation.kmz','application/vnd.google-earth.kmz')
    st.download_button('QGIS • portable project + layers',(ROOT/'outputs/WR_V1_0B_QGIS.zip').read_bytes(),'WR_V1_0B_QGIS.zip','application/zip')
    st.download_button('Water screening • CSV',(E/'outputs/water_area.csv').read_bytes(),'water_area.csv','text/csv')
    st.markdown('**Missing official records:** gate/offtake, confirmed feeder continuity or pipeline, as-built chainage, surveyed inverts, source/reception water levels, official 91-lake schedule.')
    st.markdown((E/'README.md').read_text())
