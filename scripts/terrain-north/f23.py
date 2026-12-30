import rasterio,numpy as np
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
P="/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/"
o=np.full((8600,3700),-9999,'f4')
for u in('CA_SanFrancisco_B23/TIFF/USGS_1M_10_x54y418_CA_SanFrancisco_B23.tif','CA_CaliforniaGaps_B23/TIFF/USGS_1M_10_x54y418_CA_CaliforniaGaps_B23.tif','CA_CaliforniaGaps_B23/TIFF/USGS_1M_10_x54y417_CA_CaliforniaGaps_B23.tif'):
    with rasterio.open(P+u) as s, WarpedVRT(s,crs='EPSG:6339',transform=from_origin(541800,4177200,1,1),width=3700,height=8600,resampling=Resampling.bilinear,nodata=-9999) as v:
        a=v.read(1);print(u[:24],(a>-9000).mean());o=np.where(a>-9000,a,o)
np.save('dem_2023.npy',o)
