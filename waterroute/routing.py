"""Dijkstra on (row,col,chainage steps,lateral direction). East-monotone 4-neighbor prototype."""
import heapq, math
from .hydraulics import normal_depth
from .cost import cell_cost

def solve(grid,source,target,p):
    grid.validate();p.validate()
    nr,nc=grid.dem.shape
    if any(not(0<=r<nr and 0<=c<nc) for r,c in [source,target]):raise ValueError("endpoints outside grid")
    if grid.blocked[source] or grid.blocked[target] or target[1]<=source[1]:raise ValueError("blocked endpoint or non-east target")
    dx=grid.cell_m;y=normal_depth(p.flow_m3s,p.width_m,p.side_slope,p.roughness,p.slope)
    if cell_cost(grid.dem[source],p.source_bed_m,dx,grid.roads[source],grid.catchment_km2[source],p,y) is None:raise ValueError("infeasible source")
    start=(*source,0,0);dist={start:0.};prev={};heap=[(0.,start)];end=None
    while heap:
        g,state=heapq.heappop(heap)
        if g!=dist.get(state):continue
        r,c,k,lat=state
        if (r,c)==target:
            # nominal depth only; loss-adjusted tail verified separately.
            if p.source_bed_m-p.slope*k*dx+y>=p.min_tail_wse_m:
                end=state;break
            continue
        if k>=p.max_steps:continue
        for dr,dc in ((0,1),(-1,0),(1,0)):
            if dr and lat and dr!=lat:continue # cannot reverse within a column, hence no repeats
            rr,cc=r+dr,c+dc
            if not(0<=rr<nr and 0<=cc<nc) or cc>target[1] or grid.blocked[rr,cc]:continue
            kk=k+1;bed=p.source_bed_m-p.slope*kk*dx
            v=cell_cost(grid.dem[rr,cc],bed,dx,grid.roads[rr,cc],grid.catchment_km2[rr,cc],p,y)
            if v is None:continue
            new=(rr,cc,kk,dr);ng=g+v['cost_proxy']
            if ng<dist.get(new,math.inf):
                dist[new]=ng;prev[new]=state;heapq.heappush(heap,(ng,new))
    if end is None:raise ValueError("no feasible path on restricted graph")
    path=[];s=end
    while True:
        path.append(s)
        if s==start:break
        s=prev[s]
    path.reverse()
    return path,dist[end]
