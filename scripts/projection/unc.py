import re,numpy as np
from shapely.geometry import LineString,Polygon
from pyproj import Transformer
G=Transformer.from_crs(6318,6339,always_xy=True).transform
z=np.load('/tmp/d/prof.npz');x,r,nx,nr=(z[k] for k in('x','r','nx','nr'));s=open('/tmp/d/km/LetItGoSea/doc.kml',errors='ignore').read()
import json;u=json.load(open('/tmp/n/coast_old.json'))
B={}
for c in s.split('<Placemark')[1:]:
    m=re.search(r'"SLR">(\d+)<',c)
    if not m:continue
    for q in re.findall(r'<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>',c,re.S):
        a=np.array([t.split(',')[:2] for t in q.split()],float)
        if a[:,1].max()>37.62 and a[:,1].min()<37.67 and a[:,0].min()<-122.45:X,Y=G(a[:,0],a[:,1]);B.setdefault(int(m[1]),[]).append(Polygon(np.c_[X-541800,4168800-Y]).buffer(0))
for k in sorted(B):
    w=[]
    for i in range(50,257,6):
        ray=LineString([(x[i]-100*nx[i],r[i]-100*nr[i]),(x[i]+900*nx[i],r[i]+900*nr[i])]);w.append(sum(ray.intersection(p).length for p in B[k]))
    print(k,'95% full width m median',np.median(w).round(1),'mean',np.mean(w).round(1))
