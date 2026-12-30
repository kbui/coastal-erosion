import re
S0=open('/tmp/d/build.py').read()
import numpy as np,json
old=json.load(open('/home/user/pacifica-3d/coast.json')) if not __import__('os').path.exists('coast_old.json') else json.load(open('coast_old.json'))
json.dump(old,open('coast_old.json','w'),separators=(',',':'))
# ---- helpers and imports from the first build
hdr=S0[:S0.index("z=np.load('prof.npz')")];exec(hdr)
from scipy.spatial import cKDTree
import shapefile
A0=140
z=np.load('prof.npz');e=np.load('edge.npz');q=np.load('ret.npz')
xr,rr,nxr,nrr=(z[k][A0:] for k in('x','r','nx','nr'));retN=q['ret'][A0:];xeN=q['xe'][A0:];topN=e['top'][A0:];M=len(xr)
def fillsm(v,s=4):
    w=np.isfinite(v).astype(float);v=np.nan_to_num(v);return gaussian_filter1d(v*w,s)/np.maximum(gaussian_filter1d(w,s),1e-6),gaussian_filter1d(w,s)
xefN,_=fillsm(np.where(np.abs(xeN)<150,xeN,np.nan),1.2);_,w=fillsm(retN[:,5]);validN=(w>.35)&np.isfinite(topN)
T=old['tr'];g_=lambda k:np.array([np.nan if v is None else v for v in T[k]],float)
x=np.r_[xr,g_('x')];r=np.r_[rr,g_('y')+8400];nx=np.r_[nxr,g_('nx')];nr=np.r_[nrr,g_('ny')];xef=np.r_[xefN,np.nan_to_num(g_('edge'))];valid=np.r_[validN,g_('valid')>0];n=len(x)
print('M',M,'n',n,'seam m',np.hypot(x[M]-x[M-1],r[M]-r[M-1]))
F=3.281
for nm,a,b in[('funston 150-260',150,260),('funston 150-330',150,330),('330-470',330,470),('470-560',470,560),('560-680',560,680),('680-770',680,770),('770-861',770,861),('all 150-770',150,770)]:
    v=retN[a-A0:b-A0,5];print(nm,'mean ft',round(np.nanmean(v)*F),'max',round(np.nanmax(v)*F),'n',np.isfinite(v).sum())
# ---- USGS CoSMoS
G_=Transformer.from_crs(6318,6339,always_xy=True).transform
def pts_(f):
    P={}
    for c in open(f,errors='ignore').read().split('<Placemark')[1:]:
        a=dict(re.findall(r'name="(\w+)">([^<]*)<',c));k=re.search(r'<coordinates>\s*([-\d.]+),([-\d.]+)',c)
        if k and -122.53<float(k[1])<-122.47 and 37.655<float(k[2])<37.74:
            X,Y=G_(float(k[1]),float(k[2]));P[(a['Cosmos_ID'],float(a.get('SLR') or a.get('SLR__cm_') or 0))]=(X-541800,4177200-Y)
    return P
Bp=pts_('/tmp/d/km/LetItGoBas/doc.kml');U={}
for m,k in(('HoldTheLine','hold'),('LetItGo','none')):
    P=pts_(f'/tmp/d/km/{m}points/doc.kml');by={}
    for (d,c),(X,Y) in P.items():
        if (d,0.0) in Bp:by.setdefault(d,[]).append((c,np.hypot(X-Bp[(d,0.0)][0],Y-Bp[(d,0.0)][1])))
    rows=[]
    for d,s in by.items():
        s.sort();bx,byy=Bp[(d,0.0)];D=np.hypot(x-bx,r-byy);i=int(D.argmin())
        if D[i]<170:cm,v=map(np.array,zip(*s));rows.append((i,[float(np.interp(c,cm,v)) for c in(48.8,94.5,198.1)]))
    rows.sort();ii=np.array([a[0] for a in rows]);ii,uq=np.unique(ii,return_index=True);V=np.array([rows[j][1] for j in uq])
    print(k,[(i+A0,round(v[1])) for i,v in zip(ii,V) if i<M+30])
    U[k]={c:gaussian_filter1d(np.interp(np.arange(n),ii,V[:,j]),3)[:M] for j,c in enumerate(('low','mid','high'))}
pvN=np.array([np.abs(ii-i).min()<=16 for i in range(M)])&validN
f1=lambda a,d=1:[None if not np.isfinite(t) else round(float(t),d) for t in a]
ed=lambda a:[int(t) for t in a]
fw=Transformer.from_crs(6339,6318,always_xy=True);latN=fw.transform(541800+xr,4177200-rr)[1]
new=dict(lat=f1(latN,5),x=f1(xr),y=f1(rr-8400),nx=f1(nxr,3),ny=f1(nrr,3),edge=f1(xefN),valid=ed(validN),top=f1(topN),pv=ed(pvN),e29=[None]*M)
tr={k:v+T[k] for k,v in new.items()}
tr['ret']=[f1(retN[:,m])+T['ret'][m] for m in range(6)]
tr['u']={k:{c:f1(U[k][c])+T['u'][k][c] for c in U[k]} for k in U}
# ---- terrain, buildings, roads (north frame)
G={}
for k in('coned','2010usace','2014','2016','2023'):
    v=np.vstack([np.load(f'dem_{k}.npy')[:8400],np.load(f'/tmp/d/dem_{k}.npy')[:1100]]);G[k]=np.where(v<-9000,np.nan,v)
P={}
for k in('1997','1998'):
    a=np.load(f'med_{k}.npy');a=a[a[:,1]>4168800];b=np.load(f'/tmp/d/med_{k}.npy');p=np.vstack([a[:,:4],b[:,:4]]);p[:,0]-=541800+1.6;p[:,1]=4177200-p[:,1];p[:,2]-=.52;P[k]=p[p[:,1]<9500]
inv=Transformer.from_crs(6318,6339,always_xy=True).transform
loc=lambda a,c,*_:(np.asarray(inv(a,c)[0])-541800,4177200-np.asarray(inv(a,c)[1]))
seen=set();bl=[];BJ=json.load(open('building.json'))+json.load(open('/tmp/d/building.json'))
for b in BJ:
    if b['id'] in seen:continue
    seen.add(b['id']);g=shape(b['g']);g=max(g.geoms,key=lambda a:a.area) if g.geom_type=='MultiPolygon' else g
    c=g.centroid;X,Y=loc(c.x,c.y)
    if Y>9700 or X>3700 or Y<900:continue
    g=stf(loc,shapely.force_2d(g)).simplify(.6)
    if g.area<18:continue
    bl.append((g,float(b.get('height') or (b.get('num_floors') or 0)*3.1 or (5.5 if g.area>60 else 3.5))))
rd=[];seen=set();W={'motorway':16,'trunk':16,'primary':13,'secondary':11,'tertiary':10,'residential':8,'unclassified':8,'service':5}
for s in json.load(open('segment.json'))+json.load(open('/tmp/d/segment.json')):
    if s['id'] in seen:continue
    seen.add(s['id'])
    if s['subtype']=='road' and s.get('class') in W and s['g']['type']=='LineString':rd.append((stf(loc,shapely.force_2d(shape(s['g']))).buffer(W[s['class']]/2),W[s['class']]))
base_xy=cKDTree(np.c_[x,r]);bd=[]
for g,h in bl:
    c=np.array(g.exterior.coords);_,i0=base_xy.query([g.centroid.x,g.centroid.y]);ii=np.arange(max(0,i0-6),min(n,i0+7))
    o=(c[:,0,None]-x[ii])*nx[ii]+(c[:,1,None]-r[ii])*nr[ii];t=np.abs((c[:,0,None]-x[ii])*nr[ii]-(c[:,1,None]-r[ii])*nx[ii]);o=np.where(t<9,o-xef[ii],np.inf);j=np.unravel_index(o.argmin(),o.shape)
    bd.append((int(ii[j[1]]),float(o[j])) if np.isfinite(o[j]) else (int(i0),999.))
ex=[[i,round(d,1)] for i,d in bd if i<M+3 and valid[i] and -25<d<340]+[[i+M,d] for i,d in old['bld'] if i>=3]
print('buildings',len(bl),'exposed list',len(ex),'north within 100ft',sum(1 for i,d in ex if i<M and d<30))
u=lambda a:a-A0
S=[('funston','Fort Funston',u(150),u(330),3,-190,420),('olympic','Olympic Club shore',u(330),u(470),3,-190,420),('thornton','Thornton Beach',u(470),u(560),2.5,-190,420),('dalycity','Daly City cliffs',u(560),u(680),3,-190,420),('northridge','Northridge bluffs',u(680),u(770),2.5,-190,420),('mussel','Mussel Rock',u(770),M+54,3,-230,420)]
def samp(g,C,Rr):
    return map_coordinates(np.nan_to_num(g,nan=0),[Rr-.5,C-.5],order=1),map_coordinates((~np.isnan(g)).astype(float),[Rr-.5,C-.5],order=1)>.99
enc=lambda a:base64.b64encode(zlib.compress(a.tobytes(),9)).decode()
body=S0[S0.index("for sid,nm,a,b,st,c0,c1 in S:"):S0.index("# overview")]
body=body.replace("|far,ref","|far|(gapd>8),ref").replace(">70\n",">260\n").replace(" | (v<ref-1.2)&(ref>6)","")
body=body.replace("v=LinearNDInterpolator(","gapd=cKDTree(p[:,:2]).query(np.c_[C.ravel(),Rr.ravel()])[0].reshape(C.shape);v=LinearNDInterpolator(")
body=body.replace("    out.update(L)","    out['1998']=np.where((out['1998']>out['1997']+4)&(ref>6),out['1997'],out['1998'])\n    out.update(L)")
body=body.replace("y0=round(float(y0),1)","y0=round(float(y0)-8400,1),abs=1").replace("/tmp/site/","/home/user/pacifica-3d/")
exec(body)
json.dump(dict(tr=tr,ex=ex),open('tr.json','w'))
