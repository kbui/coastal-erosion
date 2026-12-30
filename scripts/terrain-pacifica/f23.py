import rasterio,numpy as np
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
P="/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_CaliforniaGaps_B23/TIFF/USGS_1M_10_x54y41%s_CA_CaliforniaGaps_B23.tif"
o=np.full((9600,3700),-9999,'f4')
for k in '76':
    with rasterio.open(P%k) as s:
        print(s.crs.to_string()[:40],s.tags())
        with WarpedVRT(s,crs='EPSG:6339',transform=from_origin(541800,4168800,1,1),width=3700,height=9600,resampling=Resampling.bilinear,nodata=-9999) as v:
            a=v.read(1);o=np.where(a>-9000,a,o)
np.save('dem_2023.npy',o);print((o>-9000).mean(),o[o>-9000].min())
