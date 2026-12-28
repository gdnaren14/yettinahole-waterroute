# Data boundary and architecture
```mermaid
flowchart TB
  A[Archived Sentinel-2, Copernicus DSM, OSM] --> B[Evidence loader]
  B --> C[CesiumJS globe / 2D fallback]
  B --> D[QGIS and Google Earth observation exports]
  B --> E[Streamlit evidence and export pages]
  F[Synthetic local test grid] --> G[WaterRoute Dijkstra and hydraulic screening]
  G --> H[Streamlit simulator / local CSV]
  I[Missing official survey and feeder data] --> J[Real routing BLOCKED]
```
No coordinate transformation from synthetic grid to Earth is implemented. 3D ellipsoid and 2D fallback share the exact archived image rectangle. DSM is separate.
