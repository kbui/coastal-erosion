import numpy as np,shapefile,shapely
from shapely.geometry import LineString
from pyproj import Transformer
z=np.load('prof.npz');q=np.load('ret.npz');ret,xe=q['ret'],q['xe'];x,r,nx,nr=(z[k] for k in('x','r','nx','nr'));n=len(x)
_a=Transformer.from_crs(4269,4267,always_xy=True).transform
_b=Transformer.from_crs(6318,6339,always_xy=True).transform
def inv(X,Y):
    A,B=_a(X,Y);return _b(A,B)
print('shift m',np.subtract(_b(*_a(-122.4935,37.65)),_b(-122.4935,37.65)))
def load(f):
    o=[]
    s=shapefile.Reader(f,encoding='latin1')
    for sr in s.iterShapeRecords():
        b=sr.shape.bbox
        if b[2]<-122.53 or b[0]>-122.48 or b[3]<37.58 or b[1]>37.668:continue
        ps=list(sr.shape.parts)+[len(sr.shape.points)]
        for a,c in zip(ps,ps[1:]):
            p=np.array(sr.shape.points[a:c]);X,Y=inv(p[:,0],p[:,1]);o.append((LineString(np.c_[np.asarray(X)-541800,4168800-np.asarray(Y)]),sr.record['DATE_'],sr.record['DESCR']))
    return o
out={}
for k,f in(('30','ccal/cencal1929_1935.shp'),('98','ccal/cencal1988_2002.shp')):
    L=load(f);print(k,len(L),{(a[1],a[2]) for a in L});v=np.full(n,np.nan)
    for i in range(n):
        ray=LineString([(x[i]-250*nx[i],r[i]-250*nr[i]),(x[i]+200*nx[i],r[i]+200*nr[i])])
        d=[]
        for g,_,_ in L:
            t=ray.intersection(g)
            for p in getattr(t,'geoms',[t]):
                if p.geom_type=='Point':d.append((p.x-x[i])*nx[i]+(p.y-r[i])*nr[i])
        if d:v[i]=min(d,key=abs) if k=='98' else max(d)
    out[k]=v
np.savez('usgs.npz',**out)
xe97=xe-ret[:,5]
for a,b in[(0,50),(50,130),(130,180),(180,215),(215,257),(257,300),(300,375),(500,620),(620,700),(900,980),(980,1226)]:
    s=slice(a,b);print(a,b,'n30',np.isfinite(out['30'][s]).sum(),'30->97 med',np.nanmedian((xe97-out['30'])[s]).round(1),'mean',np.nanmean((xe97-out['30'])[s]).round(1),'n98',np.isfinite(out['98'][s]).sum(),'98-mine97',np.nanmedian((out['98']-xe97)[s]).round(1),'97-23',np.nanmean(ret[s,5]).round(1))
s=shapefile.Reader('ccal/cencal_transects.shp',encoding='latin1');e=[]
for sr in s.iterShapeRecords():
    p=sr.shape.points[0]
    if -122.53<p[0]<-122.47 and 37.58<p[1]<37.67:e.append((p[1],sr.record['EPR'],sr.record['ShorelineD']))
e.sort(reverse=True);print(len(e),[(round(a,4),b) for a,b,_ in e][::6],{c for *_,c in e})
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,a=plt.subplots(1,3,figsize=(18,14))
for ax,(lo,hi) in zip(a,[(500,1500),(1500,3000),(4800,6500)]):
    ax.plot(x+nx*xe,r+nr*xe,'k',lw=1);ax.plot(x+nx*xe97,r+nr*xe97,'g',lw=1)
    for k,f,c in(('30','ccal/cencal1929_1935.shp','b'),('98','ccal/cencal1988_2002.shp','r')):
        for g,_,_ in load(f):ax.plot(*np.array(g.coords).T,c,lw=1.5)
    ax.set_ylim(hi,lo);m=x[(r>lo)&(r<hi)];ax.set_xlim(m.min()-250,m.max()+250);ax.set_aspect('equal')
plt.tight_layout();plt.savefig('cc.png',dpi=55)
