from dataclasses import dataclass
import numpy as np
@dataclass
class Grid:
    dem: np.ndarray
    blocked: np.ndarray
    roads: np.ndarray
    catchment_km2: np.ndarray
    cell_m: float
    provenance: str = "SYNTHETIC_LOCAL_GRID"
    def validate(self):
        if self.dem.ndim!=2 or any(a.shape!=self.dem.shape for a in [self.blocked,self.roads,self.catchment_km2]):raise ValueError("shape mismatch")
        if self.cell_m<=0 or not np.isfinite(self.dem).all() or not np.isfinite(self.catchment_km2).all() or np.any(self.catchment_km2<0):raise ValueError("invalid data")
        if self.provenance!="SYNTHETIC_LOCAL_GRID":raise ValueError("real-world routing gated; survey validation not implemented")
