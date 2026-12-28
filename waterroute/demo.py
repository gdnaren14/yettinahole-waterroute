"""Deterministic synthetic test case, no real geographical coordinates."""
import numpy as np
from dataclasses import replace
from .grid import Grid
from .cost import Params
from .routing import solve
from .audit import audit
def terrain():
    r,c=np.indices((31,51))
    dem=100.6-0.032*c+0.45*np.sin(r/4)+3.0*np.exp(-((c-24)/5)**2-((r-15)/6)**2)
    blocked=np.zeros(dem.shape,bool);blocked[12:19,20:29]=True
    roads=np.zeros(dem.shape,bool);roads[:,13]=True
    ca=np.zeros(dem.shape);ca[:,35]=1.6;ca[0:10,35]=0.3
    return Grid(dem,blocked,roads,ca,30.),(15,2),(15,48)
def run(p=None):
    grid,source,target=terrain();p=p or Params()
    path,cost=solve(grid,source,target,p);rows,summary=audit(grid,path,p)
    assert abs(cost-summary['cost_proxy'])<1e-6
    return grid,rows,summary
