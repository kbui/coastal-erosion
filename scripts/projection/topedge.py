import re,json,numpy as np
from pyproj import Transformer
G=Transformer.from_crs(6318,6339,always_xy=True).transform
n=json.load(open('/home/user/pacifica-3d/coast.json'));T=n['tr'];M=721
f=lambda k:np.array([np.nan if v is None else v for v in T[k]],float)
x,y,nx,ny,e=(f(k) for k in('x','y','nx','ny','edge'))
rows=[]
for c in open('/tmp/d/km/LetItGoBas/doc.kml',errors='ignore').read().split('<Placemark')[1:]:
    q=re.search(r'<coordinates>\s*([-\d.]+),([-\d.]+)',c)
    if q and -122.53<float(q[1])<-122.47 and 37.63<float(q[2])<37.74:
        X,Y=G(float(q[1]),float(q[2]));X-=541800;Y=4168800-Y
        # transect whose normal line passes closest, within reach
        o=(X-x)*nx+(Y-y)*ny-np.nan_to_num(e);s=np.abs((X-x)*ny-(Y-y)*nx);s[np.abs(o)>400]=1e9
        i=int(np.argmin(s));rows.append((i,o[i],s[i]))
rows.sort();a=np.array(rows)
for i,o,s in rows:
    if i<M+20 or i%1==0 and i<M+260:print(i,round(o*3.28),'ft',end='; ')
ii=a[:,0];off=np.interp(np.arange(1947),ii,a[:,1])
np.save('/tmp/w/topoff.npy',off)
u=np.array(T['u']['none']['mid']);uh=np.array(T['u']['hold']['mid']);pv=np.array(T['pv'],bool);sh=dict(zip([2023,2030,2040,2050,2060,2070,2080,2090,2100,2125,2150,2175,2200],n['proj']['mid']['m']))
print()
for yy in(2050,2100,2150,2200):
    for nm,U in(('none',u),('hold',uh)):
        r=[sum(1 for i,d in n['bld'] if A<=i<B and pv[i] and U[i]*sh[yy]>=max(d-(max(0,off[i]) if (use and i<M) else 0),1 if not use else -1e9 if d>0 and False else 1)) for A,B in((0,M),(M,1947)) for use in(0,1)]
        print(yy,nm,'north lower edge',r[0],'north USGS top edge',r[1],'| Pacifica',r[2])
D=[(i,d-off[i],d) for i,d in n['bld'] if i<M];print('north bld already seaward of USGS edge',sum(t<0 for _,t,_ in D),'within 50 ft',sum(0<=t<15 for _,t,_ in D))
R={'funston':(10,190),'olympic':(190,330),'thornton':(330,420),'dalycity':(420,540),'northridge':(540,630),'mussel':(630,721)}
for k,(A,B) in R.items():
    t=[q for i,q,_ in D if A<=i<B];print(k,'offset ft',np.round(np.percentile(off[A:B],[10,50,90])*3.28),'nearest to top edge ft',np.round(np.sort(t)[:4]*3.28) if t else None)
