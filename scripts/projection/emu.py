import re,numpy as np,json
from pyproj import Transformer
G=Transformer.from_crs(6318,6339,always_xy=True).transform
def pts(f):
    P={}
    for c in open(f,errors='ignore').read().split('<Placemark')[1:]:
        a=dict(re.findall(r'name="(\w+)">([^<]*)<',c));q=re.search(r'<coordinates>\s*([-\d.]+),([-\d.]+)',c)
        if q and -122.53<float(q[1])<-122.47 and 37.58<float(q[2])<37.74:
            X,Y=G(float(q[1]),float(q[2]));P[(a['Cosmos_ID'],float(a.get('SLR') or 0))]=(X,Y,a.get('hist_ER'),float(q[2]))
    return P
B=pts('/tmp/d/km/LetItGoBas/doc.kml');P=pts('/tmp/d/km/LetItGopoints/doc.kml');H=pts('/tmp/d/km/HoldTheLinepoints/doc.kml')
S=sorted({k[1] for k in P});print('n',len(B),S)
rows=[]
for (c,_),(x,y,h,la) in sorted(B.items(),key=lambda t:-t[1][3]):
    f=lambda Q:[np.hypot(Q[(c,s)][0]-x,Q[(c,s)][1]-y) if (c,s) in Q else np.nan for s in S]
    a=f(P);b=f(H);rows.append((la,float(h),*a));print(c,round(la,4),h,np.round(a).astype(object),'hold',np.round(b)[[3,7]])
R=np.array(rows);np.save('/tmp/w/cos.npy',R)
q=R[:,2:]/R[:,1:2]
print('retreat / hist rate (equiv years): median',np.nanmedian(q,0).round(0),'p10',np.nanpercentile(q,10,0).round(0),'p90',np.nanpercentile(q,90,0).round(0))
