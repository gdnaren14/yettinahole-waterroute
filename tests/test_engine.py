import unittest
from dataclasses import replace
import numpy as np
from waterroute.demo import terrain,run
from waterroute.cost import Params,cell_cost
from waterroute.hydraulics import normal_depth,manning_q
from waterroute.routing import solve
class Tests(unittest.TestCase):
 def test_manning_inverse(self):
  p=Params();y=normal_depth(p.flow_m3s,p.width_m,p.side_slope,p.roughness,p.slope)
  self.assertAlmostEqual(manning_q(p.width_m,y,p.side_slope,p.roughness,p.slope),p.flow_m3s,places=9)
 def test_path(self):
  g,rows,s=run();cells=[(x['row'],x['col']) for x in rows]
  self.assertEqual(cells[0],(15,2));self.assertEqual(cells[-1],(15,48));self.assertEqual(len(cells),len(set(cells)))
  self.assertTrue(all(not g.blocked[x] for x in cells))
  self.assertTrue(all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip(cells,cells[1:])))
  self.assertTrue(all(b['bed_m']<a['bed_m'] for a,b in zip(rows,rows[1:])))
  self.assertAlmostEqual(s['initial_flow_m3s']-s['terminal_flow_m3s'],s['loss_m3s'],places=10)
  self.assertTrue(s['tail_screen_pass']);self.assertGreater(s['road_cells'],0)
 def test_barrier(self):
  g,a,b=terrain();g.blocked[:,25]=True
  with self.assertRaises(ValueError):solve(g,a,b,Params())
 def test_bad_tail(self):
  g,a,b=terrain()
  with self.assertRaises(ValueError):solve(g,a,b,replace(Params(),min_tail_wse_m=105))
 def test_real_grid_gate(self):
  g,a,b=terrain();g.provenance='REAL_DEM'
  with self.assertRaises(ValueError):solve(g,a,b,Params())
 def test_rates(self):
  p=Params();self.assertIsNone(cell_cost(200,100,30,False,0,p,1))
  self.assertGreater(cell_cost(101,100,30,True,2,p,1)['cost_proxy'],0)
 def test_bad_slope(self):
  with self.assertRaises(ValueError):run(replace(Params(),slope=0))
if __name__=='__main__':unittest.main()
