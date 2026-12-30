import rasterio,sys,numpy as np,time
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
B="/vsicurl/https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/"
S={'coned':'CA_Central_CoNED_DEM_2017_8657/CA_Central_CoNED_DEM_2017_m8657_EPSG-3717.vrt',
'2010ccc':'California_Lidar_DEM_2009_1131/California_Lidar_DEM_2009_EPSG-3717.vrt',
'2010usace':'USACE_CA_DEM_2010_9438/USACE_CA_DEM_2010_m9438_EPSG-4269.vrt',
'2014':'USACE_California_Topobathy_DEM_2014_5189/USACE_California_Topobathy_DEM_2014_1.vrt',
'2016':'West_Coast_El_Nino_DEM_2016_6260/West_Coast_El_Nino_DEM_2016_EPSG-6339.vrt'}
k=sys.argv[1];t=time.time()
T=from_origin(541800,4177200,1,1);W,H=3700,8600
with rasterio.open(B+S[k]) as s:
    crs='EPSG:6318' if k in('2014','2010usace') else ('EPSG:6339')
    # all NAD83 realisations treated alike (datum shifts are cm-level)
    with WarpedVRT(s,src_crs=crs,crs='EPSG:6339',transform=T,width=W,height=H,resampling=Resampling.bilinear,nodata=-9999) as v:
        a=v.read(1).astype('f4')
np.save(f'dem_{k}.npy',a);print(k,(a>-9000).mean(),a[a>-9000].min(),a.max(),round(time.time()-t))
