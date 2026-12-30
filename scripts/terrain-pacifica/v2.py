import re,json,numpy as np,shapely
from shapely.geometry import LineString,Polygon
from scipy.ndimage import gaussian_filter1d
from pyproj import Transformer
exec(open('cmpc.py').read().split("out={}")[0])
co=json.load(open('/home/user/pacifica-3d/coast.json'));T=co['tr'];xef=np.array([np.nan if v is None else v for v in T['edge']],float);xef=np.nan_to_num(xef)
G=Transformer.from_crs(6318,6339,always_xy=True).transform
# 1929 edge: seaward-most crossing, so ravine loops are skipped
L=load('ccal/cencal1929_1935.shp');e29=np.full(n,np.nan)
for i in range(50,257):
    ray=LineString([(x[i]-160*nx[i],r[i]-160*nr[i]),(x[i]+60*nx[i],r[i]+60*nr[i])]);d=[]
    for g,_,_ in L:
        t=ray.intersection(g)
        d+=[(p.x-x[i])*nx[i]+(p.y-r[i])*nr[i] for p in getattr(t,'geoms',[t]) if p.geom_type=='Point']
    if d:e29[i]=min(d)
xe97=xe-ret[:,5];tot=xe-e29
g=np.isfinite(tot);bad=np.abs(tot-np.nanmedian(tot))>70;tot[bad]=np.nan;e29[bad]=np.nan
F=3.281
print('1929->2023 ft mean',np.nanmean(tot)*F,'median',np.nanmedian(tot)*F,'n',np.isfinite(tot).sum(),'1929->97 mean',np.nanmean((xe97-e29))*F,'per yr',np.nanmean(xe97-e29)*F/68.1,'97-23/yr',np.nanmean(ret[50:257,5])*F/26)
for a,b in((50,130),(128,216),(206,257)):print(a,b,np.nanmean(tot[a:b])*F)
def pts(f):
    P={}
    for c in open(f,errors='ignore').read().split('<Placemark')[1:]:
        a=dict(re.findall(r'name="(\w+)">([^<]*)<',c));q_=re.search(r'<coordinates>\s*([-\d.]+),([-\d.]+)',c)
        if q_ and -122.53<float(q_[1])<-122.47 and 37.58<float(q_[2])<37.67:
            X,Y=G(float(q_[1]),float(q_[2]));P[(a['Cosmos_ID'],float(a.get('SLR') or a.get('SLR__cm_') or 0))]=(X-541800,4168800-Y,a.get('hist_ER'))
    return P
B=pts('km/LetItGoBas/doc.kml');print('baseline',len(B))
U={}
for m,k in(('HoldTheLine','hold'),('LetItGo','none')):
    P=pts(f'km/{m}points/doc.kml')
    rows=[]
    for (cid,_),(bx,by,h) in B.items():
        s=sorted((c,np.hypot(P[(d,c)][0]-bx,P[(d,c)][1]-by)) for d,c in P if d==cid)
        if not s:continue
        i=int(np.argmin(np.hypot(x+nx*xef-bx,r+nr*xef-by)));cm,v=map(np.array,zip(*s));rows.append((i,[float(np.interp(c,cm,v)) for c in(48.8,94.5,198.1)],float(h),float(np.hypot(x[i]+nx[i]*xef[i]-bx,r[i]+nr[i]*xef[i]-by))))
    rows.sort();print(k,[(i,[round(t) for t in v],round(h,2),round(o)) for i,v,h,o in rows if i<340 or 500<i<760])
    ii=np.array([a[0] for a in rows]);ii,uq=np.unique(ii,return_index=True);V=np.array([rows[j][1] for j in uq])
    U[k]={c:gaussian_filter1d(np.interp(np.arange(n),ii,V[:,j]),3) for j,c in enumerate(('low','mid','high'))}
gap=np.array([np.abs(ii-i).min() for i in range(n)]);pv=(gap<=16)&np.array(T['valid'],bool)
pv&=np.arange(n)<1000   # southern headland slopes: baseline and tracked edge are different features
print('pv',[(a,b,pv[a:b].mean().round(2)) for a,b in((0,50),(50,257),(257,300),(300,340),(340,376),(500,620),(620,760),(900,1000))])
for k in U:print(k,{c:(np.mean(v[50:257][pv[50:257]])*F).round() for c,v in U[k].items()})
# USGS 95 % band
s=open('km/LetItGoSea/doc.kml',errors='ignore').read()
for c in s.split('<Placemark')[1:]:
    if '"SLR">100<' in c:
        pol=[]
        for q_ in re.findall(r'<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>',c,re.S):
            a=np.array([t.split(',')[:2] for t in q_.split()],float)
            if a[:,1].max()>37.62 and a[:,1].min()<37.67 and a[:,0].min()<-122.45:X,Y=G(a[:,0],a[:,1]);pol.append(Polygon(np.c_[X-541800,4168800-Y]).buffer(0))
        w=[]
        for i in range(50,257,5):
            ray=LineString([(x[i]-100*nx[i],r[i]-100*nr[i]),(x[i]+500*nx[i],r[i]+500*nr[i])]);w.append(sum(ray.intersection(p).length for p in pol))
        print('95% width m',np.mean(w),np.median(w),len(pol))
f=lambda a,d=1:[None if not np.isfinite(t) else round(float(t),d) for t in a]
T['e29']=f(e29);T['u']={k:{c:f(v) for c,v in d.items()} for k,d in U.items()};T['pv']=[int(a) for a in pv];T.pop('rate',None);T.pop('soft',None)
json.dump(co,open('/home/user/pacifica-3d/coast.json','w'),separators=(',',':'))
