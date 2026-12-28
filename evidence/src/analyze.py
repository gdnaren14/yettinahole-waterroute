"""Historical screening only; no hydraulic geometry or lake IDs are inferred."""
from pathlib import Path
from osgeo import gdal,ogr,osr
import numpy as np
from scipy.ndimage import label
import json,csv
R=Path(__file__).resolve().parents[1];D=R/'data';O=R/'outputs'
gdal.UseExceptions()
wgs=osr.SpatialReference();wgs.ImportFromEPSG(4326);wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
utm=osr.SpatialReference();utm.ImportFromEPSG(32643);utm.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr=osr.CoordinateTransformation(wgs,utm);back=osr.CoordinateTransformation(utm,wgs)
def read(p):
 ds=gdal.Open(str(p));return ds.ReadAsArray(),ds.GetGeoTransform(),ds.GetProjection()
def save(p,a,gt,crs,typ,nodata):
 ds=gdal.GetDriverByName('GTiff').Create(str(p),a.shape[1],a.shape[0],1,typ,options=['COMPRESS=DEFLATE','TILED=YES']);ds.SetGeoTransform(gt);ds.SetProjection(crs);b=ds.GetRasterBand(1);b.SetNoDataValue(nodata);b.WriteArray(a);ds=None
def csvout(n,rr):
 with (O/n).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
refs=json.loads((D/'references.geojson').read_text())['features'];rr=[f for f in refs if f['properties']['name'] in ['Kaidala Lake','Kaidala Village','Echanur Lake','Tiptur Amanikere Park']]
metrics=[];nearest=[];allfeatures=[];masks={};valids={}
for n in ('dry','wet'):
 item=json.loads((D/(n+'_item.json')).read_text());dt=item['properties']['datetime']
 g,gt,crs=read(D/(n+'_green.tif'));ir,t2,c2=read(D/(n+'_nir.tif'));s,t3,c3=read(D/(n+'_scl.tif'));assert gt==t2==t3 and crs==c2==c3 and g.shape==ir.shape==s.shape
 def reflect(a,k):
  b=item['assets'][k]['raster:bands'][0];assert item['properties'].get('earthsearch:boa_offset_applied') is True, 'Unverified offset metadata';return a.astype('float32')*b['scale']
 green=reflect(g,'green');nir=reflect(ir,'nir');den=green+nir
 valid=np.isin(s,[4,5,6])&(g!=0)&(ir!=0)&(green>=0)&(nir>=0)&(den>1e-6)
 ndwi=np.full(g.shape,-9999,dtype=np.float32);ndwi[valid]=(green[valid]-nir[valid])/den[valid]
 cand=valid&(ndwi>0.15)&(nir<0.15)
 labels,num=label(cand,structure=np.ones((3,3),dtype=np.uint8));sizes=np.bincount(labels.ravel());keep=sizes>=5;keep[0]=False;mask=keep[labels];labels[~mask]=0
 masks[n]=mask;valids[n]=valid
 save(O/(n+'_ndwi.tif'),ndwi,gt,crs,gdal.GDT_Float32,-9999)
 cls=np.where(valid,mask.astype(np.uint8),255).astype(np.uint8);save(O/(n+'_water_mask.tif'),cls,gt,crs,gdal.GDT_Byte,255)
 # polygonize 8-connected candidates with projected geometry, then export WGS84
 mem=gdal.GetDriverByName('MEM').Create('',g.shape[1],g.shape[0],1,gdal.GDT_Int32);mem.SetGeoTransform(gt);mem.SetProjection(crs);mem.GetRasterBand(1).WriteArray(labels)
 mm=gdal.GetDriverByName('MEM').Create('',g.shape[1],g.shape[0],1,gdal.GDT_Byte);mm.GetRasterBand(1).WriteArray(mask.astype('uint8'))
 vec=ogr.GetDriverByName('Memory').CreateDataSource('');ly=vec.CreateLayer('patches',utm,ogr.wkbPolygon);ly.CreateField(ogr.FieldDefn('patch_id',ogr.OFTInteger));gdal.Polygonize(mem.GetRasterBand(1),mm.GetRasterBand(1),ly,0,['8CONNECTED=8'])
 polys=[]
 for f in ly:
  geo=f.GetGeometryRef().Clone();pid=f.GetField('patch_id');center=geo.Centroid();xyz=back.TransformPoint(center.GetX(),center.GetY())
  props={'scene':n,'date':dt,'patch_id':int(pid),'area_m2':round(geo.GetArea(),1),'centroid_lon':xyz[0],'centroid_lat':xyz[1],'status':'SPECTRAL_WATER_CANDIDATE_NOT_IDENTIFIED_LAKE'}
  polys.append((geo,props));geo2=geo.Clone();geo2.Transform(back);allfeatures.append({'type':'Feature','geometry':json.loads(geo2.ExportToJson()),'properties':props})
 yy,xx=np.indices(g.shape);X=gt[0]+(xx+.5)*gt[1];Y=gt[3]+(yy+.5)*gt[5]
 for f in rr:
  name=f['properties']['name'];x,y=tr.TransformPoint(*f['geometry']['coordinates'])[:2];dist2=(X-x)**2+(Y-y)**2
  for rad in (500,1000):
   a=dist2<=rad**2;v=valid&a;w=mask&a;metrics.append({'scene':n,'date':dt,'reference':name,'radius_m':rad,'valid_pixels':int(v.sum()),'coverage_pct':round(100*v.sum()/max(a.sum(),1),2),'candidate_water_ha':round(w.sum()*.01,2),'scl_water_ha':round(((s==6)&(g!=0)&(ir!=0)&a).sum()*.01,2),'status':'SCREENING_ONLY'})
  pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(x,y)
  if polys:
   geo,pr=min(polys,key=lambda z:z[0].Distance(pt));nearest.append({'reference':name,'scene':n,'date':dt,'patch_id':pr['patch_id'],'nearest_patch_distance_m':round(geo.Distance(pt),1),'patch_area_ha':round(pr['area_m2']/10000,2),'centroid_lat':pr['centroid_lat'],'centroid_lon':pr['centroid_lon'],'status':'NOT_A_LAKE_ID_OR_INLET'})
 print(n,'valid%',round(valid.mean()*100,2),'candidate water ha',round(mask.sum()*.01,2),'patches',len(polys),flush=True)
csvout('water_area.csv',metrics);csvout('nearest_water_candidate.csv',nearest)
(O/'water_candidates.geojson').write_text(json.dumps({'type':'FeatureCollection','features':allfeatures}))
# Jointly valid change: 1=dry only, 2=wet only, 3=both, 0=neither, 255=invalid
joint=valids['dry']&valids['wet'];change=np.where(joint,masks['dry'].astype('uint8')+2*masks['wet'].astype('uint8'),255).astype('uint8')
save(O/'water_change.tif',change,gt,crs,gdal.GDT_Byte,255)
print('joint valid',int(joint.sum()),'persistent',int((change==3).sum()))
# Local unconditioned D8 surface drainage. Strict descent, no pit-fill, no edge catchment; not field drainage.
dem,dgt,dcrs=read(D/'surface_dem_30m.tif');v=np.isfinite(dem)&(dem!=-9999);nr,nc=dem.shape;flat=dem.ravel();valid=v.ravel();recv=np.full(flat.size,-1,int)
for r in range(nr):
 for c in range(nc):
  i=r*nc+c
  if not valid[i]:continue
  best=0
  for dr,dc in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   a,b=r+dr,c+dc
   if 0<=a<nr and 0<=b<nc and v[a,b]:
    slope=(dem[r,c]-dem[a,b])/(30*np.hypot(dr,dc))
    if slope>best:best=slope;recv[i]=a*nc+b
acc=valid.astype(np.int32)
for i in np.argsort(flat)[::-1]:
 if recv[i]>=0:acc[recv[i]]+=acc[i]
assert int(acc[(recv<0)&valid].sum())==int(valid.sum())
save(O/'local_d8_accumulation.tif',np.where(v,acc.reshape(dem.shape),-9999).astype('int32'),dgt,dcrs,gdal.GDT_Int32,-9999)
print('D8',int(valid.sum()),'cells; max accumulated pixels',int(acc.max()),'mass balance pass')
