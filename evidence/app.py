from pathlib import Path
import json
import pandas as pd
import streamlit as st
import pydeck as pdk
R=Path(__file__).resolve().parent
st.set_page_config(page_title="YET-V1.0G | Water reconnaissance",layout="wide")
st.title("Yettinahole / Hemavathi • Tiptur")
st.caption("Historical satellite observations • not a surveyed water supply network")
st.warning("The exact Hemavathi gate, Kaidala feeder, intervening lake and pipeline status are not verified.")
date=st.sidebar.radio("Sentinel-2 acquisition",["2025-03-31","2025-11-01"],index=1)
scene="wet" if date=="2025-11-01" else "dry"
ref=st.sidebar.selectbox("Reference",["Kaidala Lake","Kaidala Village","Echanur Lake","Tiptur Amanikere Park"])
radius=st.sidebar.radio("Screening radius (m)",[500,1000])
metrics=pd.read_csv(R/"outputs/water_area.csv")
a=metrics[(metrics.scene==scene)&(metrics.reference==ref)&(metrics.radius_m==radius)].iloc[0]
b=st.columns(3);b[0].metric("Spectral candidate area",f"{a.candidate_water_ha:.2f} ha");b[1].metric("SCL water area",f"{a.scl_water_ha:.2f} ha");b[2].metric("Valid coverage",f"{a.coverage_pct:.2f}%")
read=lambda p:json.loads((R/p).read_text())
water=read("outputs/water_candidates.geojson");water["features"]=[f for f in water["features"] if f["properties"]["scene"]==scene]
refs=read("data/references.geojson"); lon,lat=next(f["geometry"]["coordinates"] for f in refs["features"] if f["properties"]["name"]==ref)
layers=[pdk.Layer("GeoJsonLayer",water,filled=True,stroked=True,get_fill_color=[0,190,230,100],get_line_color=[0,150,190],line_width_min_pixels=1,pickable=True),pdk.Layer("GeoJsonLayer",read("data/canals.geojson"),filled=False,get_line_color=[255,170,45],line_width_min_pixels=2),pdk.Layer("GeoJsonLayer",refs,get_fill_color=[250,80,50],point_radius_min_pixels=5,pickable=True)]
st.pydeck_chart(pdk.Deck(layers=layers,initial_view_state=pdk.ViewState(latitude=lat,longitude=lon,zoom=12),map_style=None))
st.caption("Cyan: spectral candidates; orange: mapped canals (OSM); red: reference points. Blank background deliberately avoids external map dependencies.")
st.image(str(R/"docs/YET_V1_0G_Satellite.png"),caption="Actual satellite imagery with candidate mask and Kaidala reference")
st.dataframe(metrics[metrics.reference==ref],hide_index=True)
st.download_button("Google Earth Pro KMZ",(R/"outputs/YET_V1_0G.kmz").read_bytes(),"YET_V1_0G.kmz")
st.download_button("Water metrics CSV",(R/"outputs/water_area.csv").read_bytes(),"water_area.csv")
st.caption("Copernicus Sentinel-2 L2A via Earth Search; map features © OpenStreetMap contributors. No official feeder alignment implied.")
