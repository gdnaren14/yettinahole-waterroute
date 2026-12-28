# WR-V1.0B — Integrated WaterRoute Cloud GIS
Historical reconnaissance and independently developed synthetic gravity-channel screening. **Not an approved canal design**. No geographic alignment for Karadi–Kaidala is generated.
## Start on Windows or Linux
Extract the entire ZIP. Open a terminal inside WR_V1_0B.
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m unittest discover -s tests -v
```
Tested Python 3.12 / Streamlit 1.69.0. Open http://localhost:8501.
## Streamlit Community Cloud
1. Create a repository, e.g. gdnaren14/yettinahole-waterroute (or a new repository).
2. Upload **contents** of WR_V1_0B (not the outer directory or ZIP); preserve subfolders and hidden .streamlit and .github folders. Use Git rather than the GitHub browser upload for many files. Do not upload secrets; no account or token is necessary for the local archived imagery.
3. Go to https://share.streamlit.io/, sign into GitHub, create app. Repository: your chosen owner/repository; branch: main; main file path: app.py; advanced Python version: 3.12; click Deploy. Suggested subdomain yettinahole-waterroute (if available). Cloud deployment not performed here.
4. Browser must reach the pinned CesiumJS 1.147 CDN under cesium.com and allow WebGL. The archived image is bundled, not streamed live. No Cesium ion account is required, no Earth terrain or satellite service is called. The 3D globe is WGS84 ellipsoid, not elevation terrain. Use force 2D fallback when browser graphics or CDN fail. Geographic layers are clipped to the image footprint in 2D; additional features may exist outside it.
5. GitHub Actions workflow runs Python backend tests after push; does not deploy or certify browser. For a real release inspect Cloud logs and manually check both scenes and exports.
## Workspace pages
- Observation globe: archived historical Sentinel-2 imagery, mapped OSM canal/waterbody/drainage/road/rail layers, crossing candidates and published refs. Layer toggles, reset, 2D/3D switch. All geographic features are reconnaissance.
- Synthetic simulator: original V1.0A local-grid solver, flow/slope/cut sliders, chainage and profile. Results use an arbitrary local XY coordinate frame, not WGS84. Cannot be exported as geographical KML.
- Terrain & water evidence: Copernicus DSM visual, dated candidate areas in screening windows, archived satellite analysis. No surveyed invert or named tank classification implied.
- Exports & evidence status: download KMZ and portable QGIS project, evidence data, explicit missing official records.
## Desktop GIS
Google Earth Pro: File > Open outputs/WR_V1_0B_Observation.kmz. Both Sentinel true-colour scenes and map features are included; toggle folders. No approved canal. Google Earth Pro not tested here.
QGIS: open qgis/WR_V1_0B.qgz from full project. Portable standalone outputs/WR_V1_0B_QGIS.zip may be extracted to a separate folder; open qgis/WR_V1_0B.qgz there. All 17 layers are local/relative. Project CRS UTM 43N (EPSG:32643). Reopened in QGIS successfully in both locations.
## Module inventory
| ID | Code | Role |
|---|---|---|
| WR019 | app.py | four-page Streamlit workspace |
| WR020 | gis.py | archive loader and provenance |
| WR021 | tools/terrain_preview.py | DSM image |
| WR022 | frontend/globe.html | Cesium globe plus fallback |
| WR023 | waterroute/ + app.py | local chainage and hydraulic screening only |
| WR024 | evidence/data/{roads,railways,crossings}.geojson | mapped transport and geometric intersections; no confirmed structures |
| WR025 | evidence/data/canals.geojson | OSM canal candidates; not verified feeder |
| WR026 | evidence/data/waterbodies.geojson | mapped waterbody layer; not 91 beneficiaries |
| WR027 | tools/export_observation.py + qgis/build_project.py | geographical observation exports |
| WR028 | tests, workflow, README | deployment readiness and regression |
## Reproduce export
Full source artifacts from YET-V1.0G are kept under evidence; see its README. Roads/rail from YET-V1.0F. On Linux with QGIS system Python and GDAL use:
```
QT_QPA_PLATFORM=offscreen /usr/bin/python3 qgis/build_project.py
python tools/export_observation.py
/usr/bin/python3 tools/terrain_preview.py
```
For routine cloud deployment, none of QGIS, GDAL or system packages are required: generated exports and DSM image are already bundled. See evidence/README.md for acquisition, raster-processing and source limitations. Historical data have not been re-fetched for V1.0B.
## Evidence gate
The exact Hemavathi gate, intermediate lake, existing canal/pipeline continuity, site-level source and receiving water levels, sanctioned drawing, approved chainages and official 91 Tiptur tanks list are missing. The original gate in waterroute/grid.py blocks real-world routing. Neither mapping canal segments nor satellite water masks establishes flow direction, source or Yettinahole beneficiary status. No engineering construction approval or cost certification.
## References
- CesiumJS quickstart: https://cesium.com/learn/cesiumjs-learn/cesiumjs-quickstart/ (SDK loaded from pinned 1.147 CDN).
- Streamlit Community Cloud: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- Streamlit iframe: https://docs.streamlit.io/develop/api-reference/text/st.iframe
- Data sources: see evidence/README.md and evidence/data metadata; Contains modified Copernicus Sentinel data 2025; Copernicus DEM GLO-30; © OpenStreetMap contributors https://www.openstreetmap.org/copyright.

## Actual acceptance
See docs/WR_V1_0B_Verification.txt. The Streamlit screenshot shows actual configured 2D mode. The Cesium screenshot is the actual component rendered on local same-origin HTTP using the matching SDK, not a hosted Streamlit 3D screenshot. Default 2D is intentional; after 3D is ready use Switch to 3D or Tilt 3D view.
