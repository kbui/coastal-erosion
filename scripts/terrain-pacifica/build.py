import numpy as np,json,base64,zlib,shapely
from shapely.geometry import shape
from shapely.ops import transform as stf
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter1d,gaussian_filter,maximum_filter,median_filter,map_coordinates,distance_transform_edt,binary_closing
from rasterio.features import rasterize
from affine import Affine
from pyproj import Transformer
from sklearn.isotonic import IsotonicRegression
z=np.load('prof.npz');e=np.load('edge.npz');q=np.load('ret.npz');ret,xe=q['ret'],q['xe'].copy();T=np.array([1997.78,1998.30,2009.8,2014.7,2016.35,2023.8]);n=len(xe)
r,x,nr,nx=(z[k] for k in('r','x','nr','nx'))
def fillsm(v,s=4):
    w=np.isfinite(v).astype(float);v=np.nan_to_num(v);return gaussian_filter1d(v*w,s)/np.maximum(gaussian_filter1d(w,s),1e-6),gaussian_filter1d(w,s)
rate=np.full(n,np.nan);r1=np.full(n,np.nan)
for i in range(n):
    f=np.isfinite(ret[i])
    if f.sum()>=5 and f[0] and f[5]:
        y=IsotonicRegression().fit(T[f],ret[i][f]).predict(T[f]);rate[i]=max(0,np.polyfit(T[f],y,1)[0])
    if np.isfinite(ret[i,[0,1,2]]).all(): r1[i]=max(0,np.polyfit(T[:3],ret[i,:3],1)[0])
R,w=fillsm(rate);xef,_=fillsm(np.where(np.abs(xe)<120,xe,np.nan),1.2)
R2=np.zeros(n)
for a_,b_ in[(0,50),(50,257),(257,376),(376,620),(620,n)]:
    vv=rate[a_:b_];ww=np.isfinite(vv)*1.;R2[a_:b_]=gaussian_filter1d(np.nan_to_num(vv)*ww,12,mode='nearest')/np.maximum(gaussian_filter1d(ww,12,mode='nearest'),1e-6)
R=R2
print('MEAN 50-257 ft',np.nanmean(ret[50:257,5])*3.281,'max',np.nanmax(ret[50:257,5])*3.281,'n',np.isfinite(ret[50:257,5]).sum())
valid=(w>.35)&np.isfinite(e['top'])
soft=np.zeros(n,bool);soft[40:375]=True
b=slice(50,257);obs=ret[b,5]-ret[b,2];pr=r1[b]*14;g=np.isfinite(obs)&np.isfinite(pr)
print('hindcast 09-23 obs mean',obs[g].mean(),'pred mean',pr[g].mean(),'MAE',np.abs(obs-pr)[g].mean(),'smoothed MAE',np.abs(fillsm(np.where(g,obs,np.nan))[0]-fillsm(np.where(g,pr,np.nan))[0])[g].mean())
print('storm winter mean retreat transects 180-215',np.nanmean(ret[180:215,1]),'rates ft/yr',[(a,c,round(np.nanmean(R[a:c])*3.28,2)) for a,c in[(50,130),(130,180),(180,215),(215,257),(257,300),(300,375),(500,620),(980,1226)]])
inv=Transformer.from_crs(6318,6339,always_xy=True).transform;fw=Transformer.from_crs(6339,6318,always_xy=True)
lat=fw.transform(541800+x,4168800-r)[1]
G={k:np.load(f'dem_{k}.npy') for k in('coned','2010usace','2014','2016','2023')}
for k in G:G[k]=np.where(G[k]<-9000,np.nan,G[k])
bl=[]
for b in json.load(open('building.json')):
    g=shape(b['g']);g=max(g.geoms,key=lambda a:a.area) if g.geom_type=='MultiPolygon' else g
    g=stf(lambda a,c,*_:(np.asarray(inv(a,c)[0])-541800,4168800-np.asarray(inv(a,c)[1])),shapely.force_2d(g)).simplify(.6)
    if g.area<18:continue
    h=b.get('height') or (b.get('num_floors') or 0)*3.1 or (5.5 if g.area>60 else 3.5);bl.append((g,float(h)))
rd=[]
W={'motorway':16,'trunk':16,'primary':13,'secondary':11,'tertiary':10,'residential':8,'unclassified':8,'service':5}
for s in json.load(open('segment.json')):
    if s['subtype']=='road' and s.get('class') in W and s['g']['type']=='LineString':
        g=stf(lambda a,c,*_:(np.asarray(inv(a,c)[0])-541800,4168800-np.asarray(inv(a,c)[1])),shapely.force_2d(shape(s['g'])));rd.append((g.buffer(W[s['class']]/2),W[s['class']]))
# exposure per building
bd=[]
for k,(g,h) in enumerate(bl):
    c=np.array(g.exterior.coords);D=(c[:,0,None]-x)**2+(c[:,1,None]-r)**2;cx,cy=g.centroid.x,g.centroid.y
    i0=int(((cx-x)**2+(cy-r)**2).argmin());ii=np.arange(max(0,i0-6),min(n,i0+7))
    o=(c[:,0,None]-x[ii])*nx[ii]+(c[:,1,None]-r[ii])*nr[ii]; t=np.abs((c[:,0,None]-x[ii])*nr[ii]-(c[:,1,None]-r[ii])*nx[ii])
    o=np.where(t<9,o-xef[ii],np.inf);j=np.unravel_index(o.argmin(),o.shape);bd.append((int(ii[j[1]]),float(o[j])) if np.isfinite(o[j]) else (i0,999.))
print('buildings',len(bl),'within 30 m of edge',sum(valid[i] and -20<d<30 for i,d in bd))
S=[('north','Northern bluffs',50,130,2,-150,330),('esplanade','Esplanade Avenue',128,216,2,-150,330),('palmetto','Palmetto and the mobile home parks',206,292,2,-150,330),('beachblvd','Beach Boulevard and the pier',292,378,2,-190,300),('rockaway','Rockaway Beach',606,690,2.5,-190,330),('lindamar','Linda Mar',770,905,4,-1e9,1e9)]
P={}
for k in('1997','1998'):
    p=np.load(f'med_{k}.npy').copy();p[:,0]-=541800+1.6;p[:,1]=4168800-p[:,1];p[:,2]-=.55;P[k]=p
enc=lambda a:base64.b64encode(zlib.compress(a.tobytes(),9)).decode()
def samp(g,C,Rr):
    return map_coordinates(np.nan_to_num(g,nan=0),[Rr-.5,C-.5],order=1),map_coordinates((~np.isnan(g)).astype(float),[Rr-.5,C-.5],order=1)>.99
for sid,nm,a,b,st,c0,c1 in S:
    y0,y1=r[a:b].min()-20,r[a:b].max()+20
    if sid=='lindamar':xx0,xx1,y0,y1=x[a:b].min()-60,x[a:b].max()+300,r[a:b].min()-60,r[a:b].max()+260
    else:xx0,xx1=x[a:b].min()+c0,x[a:b].max()+c1
    xx0=max(1,xx0);xx1=min(3698,xx1);C,Rr=np.meshgrid(np.arange(xx0,xx1,st),np.arange(y0,y1,st));H,Wd=C.shape
    base,okb=samp(G['coned'],C,Rr);base=np.where(okb,base,np.nan)
    sm=lambda v:gaussian_filter(v,.0)
    L={}
    s23,o23=samp(G['2023'],C,Rr);s23=np.where(o23,s23,base)
    for k,g in(('2009','2010usace'),('2014','2014'),('2016','2016'),('2023','2023')):
        v,ok=samp(G[g],C,Rr);v=np.where(ok,v,np.nan);L[k]=v
    bathy=np.where(np.isnan(base),-3,base)
    for k in('2023','2016','2014','2009'):
        v=L[k]; v=np.where(np.isnan(v),np.where(s23>4,s23,bathy),v)
        v=np.where(v<1.35,np.minimum(v,np.minimum(bathy,1.3)),v);L[k]=v
    ref=L['2009'];mx=maximum_filter(ref,int(50/st)|1);gy,gx=np.gradient(ref,st);sl=np.hypot(gx,gy)
    out={}
    from scipy.spatial import cKDTree
    pts=np.c_[x+nx*xef,r+nr*xef];_,ti=cKDTree(pts).query(np.c_[C.ravel(),Rr.ravel()]);tt=ti.reshape(C.shape)
    far=((C-pts[tt,0])*nx[tt]+(Rr-pts[tt,1])*nr[tt])>70
    for k in('1997','1998'):
        p=P[k];p=p[(p[:,0]>xx0-20)&(p[:,0]<xx1+20)&(p[:,1]>y0-20)&(p[:,1]<y1+20)]
        v=LinearNDInterpolator(p[:,:2],p[:,2])(C,Rr);v=np.where(np.isnan(v),ref,v);v=median_filter(v,3)
        flat=maximum_filter((sl>.45).astype(float),3)<.5
        obj=flat&(ref>6)&(ref>mx-6) | (v<ref-1.2)&(ref>6)
        low=(ref<6)&(v>ref+7)&False
        v=np.where(obj|far,ref,np.minimum(v,mx+1))
        if sid=='beachblvd':v=np.where((ref<4)&(v>5),ref,v)
        v=np.where(np.abs(v-ref)<.5,ref,v);v=np.where((v<1.6),np.minimum(np.minimum(bathy,1.3),v),v);out[k]=median_filter(v,3)
    out.update(L)
    aff=Affine.translation(xx0-st/2,y0-st/2)*Affine.scale(st)
    road=rasterize([(g,1) for g,_ in rd],out_shape=(H,Wd),transform=aff,fill=0,dtype='uint8')
    # transect lookup
    from scipy.spatial import cKDTree
    pts=np.c_[(x+nx*np.nan_to_num(xef))[:],(r+nr*np.nan_to_num(xef))[:]]
    _,ti=cKDTree(pts).query(np.c_[C.ravel(),Rr.ravel()])
    B=[]
    for (g,h),(i,d) in zip(bl,bd):
        cx,cy=g.centroid.x,g.centroid.y
        if xx0+3<cx<xx1-3 and y0+3<cy<y1-3:
            zz=out['2023'][int((cy-y0)/st),int((cx-xx0)/st)]
            B.append([[round(float(t),1) for pt in g.exterior.coords[:-1] for t in(pt[0]-xx0,pt[1]-y0)],round(h,1),round(float(zz),1),i,round(d,1) if valid[i] else 999])
    prev=None;Z={}
    for k in('1997','1998','2009','2014','2016','2023'):
        v=np.round(out[k]*100/5).astype(np.int16); Z[k]=enc(v if prev is None else (v-prev).astype(np.int16));prev=v
    o=dict(id=sid,name=nm,a=a,b=b,w=Wd,h=H,step=st,x0=round(float(xx0),1),y0=round(float(y0),1),z=Z,road=enc(road),ti=enc(ti.astype(np.uint16)),bld=B)
    json.dump(o,open(f'/tmp/site/{sid}.json','w'),separators=(',',':'));print(sid,Wd,H,len(B),{k:round(float((out[k]-out['2023'])[(out['1997']-out['2023'])>1.5].sum()*st*st)) for k in out},len(open(f'/tmp/site/{sid}.json').read())//1024,'KB')
    np.savez(f'site_{sid}.npz',**{'y'+k:v for k,v in out.items()},C=C,R=Rr)
# overview
st=12;C,Rr=np.meshgrid(np.arange(5,3695,st),np.arange(5,9595,st))
base=G['2023'].copy();
for k in('2014','coned'):base=np.where(np.isnan(base)|(base<1.3),G[k] if k=='coned' else base,base)
base=np.where(np.isnan(base),G['coned'],base);base=np.where(np.isnan(base),G['2014'],base)
v=base[4::st,4::st][:C.shape[0],:C.shape[1]]
nan=np.isnan(v);print('ov nan',nan.mean());np.save('ovnan.npy',nan)
import urllib.request,io;from PIL import Image
lo,la=fw.transform(541800+C,4168800-Rr);zz=13;X=(lo+180)/360*2**zz;Y=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*2**zz
t=np.zeros_like(v)
for tx in np.unique(X.astype(int)):
    for ty in np.unique(Y.astype(int)):
        im=np.array(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zz}/{tx}/{ty}.png').read())).convert('RGB')).astype(float);h=im[...,0]*256+im[...,1]+im[...,2]/256-32768
        m=(X.astype(int)==tx)&(Y.astype(int)==ty);t[m]=map_coordinates(h,[((Y-ty)*256)[m],((X-tx)*256)[m]],order=1,mode='nearest')
v=np.where(nan,t,v)
road=rasterize([(g.buffer(2),1) for g,ww in rd if ww>=10],out_shape=v.shape,transform=Affine.translation(-1,-1)*Affine.scale(st),dtype='uint8',fill=0)
den=rasterize([(g,1) for g,_ in bl],out_shape=(v.shape[0]*3,v.shape[1]*3),transform=Affine.translation(-1,-1)*Affine.scale(st/3),dtype='uint8',fill=0).reshape(v.shape[0],3,v.shape[1],3).mean((1,3))
cls=np.where(road>0,200,np.round(den*100)).astype('uint8')
f1=lambda a,d=2:[None if not np.isfinite(t) else round(float(t),d) for t in a]
# measured position series, smoothed only for display of missing values
tr=dict(lat=f1(lat,5),x=f1(x,1),y=f1(r,1),nx=f1(nx,3),ny=f1(nr,3),edge=f1(xef,1),rate=f1(R,3),valid=[int(a) for a in valid],soft=[int(a) for a in soft],top=f1(e['top'],1),ret=[f1(ret[:,m],1) for m in range(6)])
ex=[[i,round(d,1)] for i,d in bd if valid[i] and -25<d<340]
json.dump(dict(w=v.shape[1],h=v.shape[0],step=st,z=enc(np.round(v*20).astype(np.int16)),cls=enc(cls),tr=tr,bld=ex),open('/tmp/site/coast.json','w'),separators=(',',':'))
