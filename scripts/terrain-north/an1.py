import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates,distance_transform_edt,median_filter
from scipy.spatial import cKDTree
from skimage.measure import find_contours
X0,Y0=541800,4177200
D={k:np.load(f'dem_{f}.npy') for k,f in {'2010':'2010ccc','2010u':'2010usace','2014':'2014','2016':'2016','2023':'2023','coned':'coned'}.items()}
for k in D: D[k]=np.where(D[k]<-9000,np.nan,D[k])
d=D['2016']; m=np.where(np.isnan(d),D['coned'],d)[::5,::5]; m=np.nan_to_num(m,nan=50)
b=gaussian_filter((m>3.5).astype(float),6)
cs=sorted(find_contours(b,.5),key=len)[::-1];print([len(c) for c in cs[:4]])
c=cs[0]*5.; 
if c[0,0]>c[-1,0]: c=c[::-1]
c=c[c[:,0]<8450]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; L=s[-1]; q=np.arange(0,L,10)
r=np.interp(q,s,c[:,0]);x=np.interp(q,s,c[:,1])
r,x=gaussian_filter1d(r,4),gaussian_filter1d(x,4)
rs,xs=gaussian_filter1d(r,10),gaussian_filter1d(x,10)
tr,tx=np.gradient(rs),np.gradient(xs);n=np.hypot(tr,tx);tr/=n;tx/=n
# southward travel: inland (east) is left => normal in (x,row)
nx,nr=tr,-tx
_k=r<4177200-4168778
r,x,nr,nx=r[_k],x[_k],nr[_k],nx[_k]
off=np.arange(-140,241.)
def prof(g):
    R=r[:,None]+nr[:,None]*off;C=x[:,None]+nx[:,None]*off
    w=map_coordinates(np.nan_to_num(g,nan=0),[R,C],order=1,cval=0);k=map_coordinates((~np.isnan(g)).astype(float),[R,C],order=1,cval=0)
    return np.where(k>.5,w/np.maximum(k,1e-3),np.nan)
P={k:prof(D[k]) for k in D}
R=r[:,None]+nr[:,None]*off;C=x[:,None]+nx[:,None]*off
E=X0+C;N=Y0-R
for k in('1997','1998'):
    p=np.load(f'pts_{k}.npy');p=p[p[:,3]!=7]
    # drop spikes: far above/below 2016/coned neighbourhood
    g=D['coned'];ri=np.clip((Y0-p[:,1]).astype(int),0,8599);ci=np.clip((p[:,0]-X0).astype(int),0,3699)
    ref=g[ri,ci];p=p[(np.isnan(ref))|(np.abs(p[:,2]-ref)<45)];p=p[p[:,2]>-1.5]
    # low point per 2 m cell
    key=(p[:,0]//2).astype(np.int64)*10**7+(p[:,1]//2).astype(np.int64);o=np.lexsort((p[:,2],key));p=p[o];_,u=np.unique(key[o],return_index=True);p=p[u]
    np.save(f'low_{k}.npy',p);print(k,len(p))
    f=LinearNDInterpolator(p[:,:2],p[:,2]);z=f(E,N);dd,_=cKDTree(p[:,:2]).query(np.c_[E.ravel(),N.ravel()]);z[dd.reshape(z.shape)>6]=np.nan;P[k]=z
np.savez('prof.npz',r=r,x=x,nr=nr,nx=nx,off=off,**{'p'+k:v for k,v in P.items()})
# registration on flat inland cells
for k in P:
    ref=P['2016'];sl=np.abs(np.gradient(ref,axis=1))<.05;q=(off>60)&(off<230);dz=(P[k]-ref)[:,q][sl[:,q]];dz=dz[np.isfinite(dz)&(np.abs(dz)<1.2)];print(k,'dz med',np.median(dz).round(3),'mad',np.median(abs(dz-np.median(dz))).round(3),'cov',np.isfinite(P[k]).mean().round(2))
