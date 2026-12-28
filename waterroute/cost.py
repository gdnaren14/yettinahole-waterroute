"""Illustrative cost proxies, not BOQ or engineering rates."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Params:
    source_bed_m: float=100.
    min_tail_wse_m: float=98.9
    slope: float=0.0005
    flow_m3s: float=0.6
    width_m: float=1.8
    side_slope: float=1.5
    roughness: float=0.017
    freeboard_m: float=0.35
    max_cut_m: float=4.
    max_fill_m: float=2.5
    max_steps: int=90
    cut_cost: float=120.
    fill_cost: float=180.
    lining_cost: float=75.
    base_cost_m: float=50.
    road_cell_penalty: float=10000.
    drainage_cell_penalty: float=18000.
    catchment_threshold_km2: float=1.
    seepage_m_s: float=1e-7
    evaporation_m_s: float=5e-8
    def validate(self):
        import math
        if not all(math.isfinite(v) for v in vars(self).values()):raise ValueError("nonfinite parameters")
        if min(self.slope,self.flow_m3s,self.width_m,self.roughness,self.base_cost_m,self.max_steps)<=0:raise ValueError("invalid hydraulic/route parameters")
        if any(v<0 for k,v in vars(self).items() if k not in ('source_bed_m','min_tail_wse_m')):raise ValueError("negative parameter")
def cell_cost(ground,bed,dx,road,catchment,p,y):
    cut=max(0,ground-bed);fill=max(0,bed-ground)
    if cut>p.max_cut_m or fill>p.max_fill_m:return None
    # earthwork screening proxy: trapezoidal cut and approximate fill footprint.
    cut_v=(p.width_m+p.side_slope*cut)*cut*dx
    fill_v=(p.width_m+2*p.side_slope*(y+p.freeboard_m)+p.side_slope*fill)*fill*dx
    lining=(p.width_m+2*y*(1+p.side_slope**2)**.5)*dx*p.lining_cost
    road_cost=p.road_cell_penalty if road else 0.
    drainage_cost=p.drainage_cell_penalty if catchment>=p.catchment_threshold_km2 else 0.
    total=p.base_cost_m*dx+cut_v*p.cut_cost+fill_v*p.fill_cost+lining+road_cost+drainage_cost
    return dict(cut_m=cut,fill_m=fill,cut_proxy_m3=cut_v,fill_proxy_m3=fill_v,road_flag=int(road),drainage_flag=int(catchment>=p.catchment_threshold_km2),cost_proxy=total)
