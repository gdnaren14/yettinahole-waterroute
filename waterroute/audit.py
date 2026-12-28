from .hydraulics import flow_properties, normal_depth
from .cost import cell_cost

def audit(grid,path,p):
    """Estimate losses at each segment, evaluate nominal uniform-flow properties."""
    q=p.flow_m3s;dy=grid.cell_m;y0=normal_depth(q,p.width_m,p.side_slope,p.roughness,p.slope)
    rows=[];total_loss=0.;cost=0.
    for r,c,k,_ in path:
        bed=p.source_bed_m-p.slope*k*dy
        h=flow_properties(q,p.width_m,p.side_slope,p.roughness,p.slope)
        if k:
            loss=(h['wetted_perimeter_m']*p.seepage_m_s+h['top_width_m']*p.evaporation_m_s)*dy
            loss=min(q,loss);q-=loss;total_loss+=loss
        else:loss=0.
        h=flow_properties(q,p.width_m,p.side_slope,p.roughness,p.slope)
        m=cell_cost(grid.dem[r,c],bed,dy,grid.roads[r,c],grid.catchment_km2[r,c],p,y0)
        if k:cost+=m['cost_proxy']
        else:
            for key in ('cost_proxy','cut_proxy_m3','fill_proxy_m3','road_flag','drainage_flag'):m[key]=0
        rows.append(dict(status='SYNTHETIC_SCREENING_ONLY',row=r,col=c,x_local_m=c*dy,y_local_m=r*dy,chainage_m=k*dy,ground_m=float(grid.dem[r,c]),bed_m=bed,wse_m=bed+h['depth_m'],flow_m3s=q,loss_m3s=loss,**h,**m))
    assert abs(p.flow_m3s-q-total_loss)<1e-10
    tail=rows[-1]['wse_m']
    return rows,dict(status='SYNTHETIC_SCREENING_ONLY',length_m=rows[-1]['chainage_m'],cost_proxy=cost,initial_flow_m3s=p.flow_m3s,terminal_flow_m3s=q,loss_m3s=total_loss,terminal_wse_m=tail,tail_screen_pass=bool(tail>=p.min_tail_wse_m),road_cells=sum(x['road_flag'] for x in rows),drainage_cells=sum(x['drainage_flag'] for x in rows),cut_proxy_m3=sum(x['cut_proxy_m3'] for x in rows),fill_proxy_m3=sum(x['fill_proxy_m3'] for x in rows))
