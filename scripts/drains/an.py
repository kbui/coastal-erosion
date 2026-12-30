import shapefile,numpy as np,json
from collections import Counter,defaultdict
from pyproj import Transformer
from scipy.interpolate import LinearNDInterpolator
Tm=Transformer.from_crs(4326,6339,always_xy=True)
def L(n):
    o=[]
    for sr in shapefile.Reader(n,encoding='latin1').iterShapeRecords():
        if sr.shape.points:
            p=np.array(sr.shape.points)[:,:2];x,y=Tm.transform(p[:,0],p[:,1]);o.append((np.c_[np.array(x)-541800,4168800-np.array(y)],sr.record.as_dict()))
    return o
P=L('td495tw7654/SLR_GDB_to_load_Pacifica_Pipelines.shp');J=L('mg422cv0115/SLR_GDB_to_load_Pacifica_Junctions.shp')
print('outfall',Counter(str(d['OUTFALL'])[:20] for _,d in J).most_common(5))
jt={d['ID']:d for _,d in J};fr=defaultdict(int)
for _,d in P:fr[d['FROM_']]+=1
z=np.load('/tmp/d/prof.npz');r_=np.load('/tmp/d/ret.npz');ret,xe=r_['ret'],r_['xe'];x,r,nx,nr=(z[k] for k in('x','r','nx','nr'))
xf=np.array([v if v is not None else 0 for v in json.load(open('/tmp/n/coast_old.json'))['tr']['edge']],float)
O=[]
for p,d in P:
    if fr[d['TO']]==0:
        e=p[np.argmin([0,1])] if False else None
        # downstream end = end farther from the FROM junction
        f=next((q for q,j in J if j['ID']==d['FROM_']),None);a,b=p[0],p[-1]
        if f is not None and np.hypot(*(a-f[0]))>np.hypot(*(b-f[0])):b=a
        i=int(np.argmin(np.hypot(x+nx*xf-b[0],r+nr*xf-b[1])));off=(b[0]-x[i])*nx[i]+(b[1]-r[i])*nr[i]-xf[i]
        if abs(off)<260:O.append(dict(i=i,off=round(float(off)),x=float(b[0]),y=float(b[1]),dia=d['DIAMETER'],g=d['GUTTER'],oc=d['OPEN_CHNL'],inv=d['DN_DATA'],id=d['ID'],note=d['DD_NOTES'],to=d['TO'],ty=jt.get(d['TO'],{}).get('TYPE')))
O.sort(key=lambda o:o['i']);print(len(O))
for o in O:print(o)
json.dump(O,open('out.json','w'))
