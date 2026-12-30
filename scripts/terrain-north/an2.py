import numpy as np
from scipy.ndimage import median_filter,gaussian_filter1d
z=np.load('prof.npz');off=z['off'];n=len(z['r'])
P={k[1:]:z[k].copy() for k in z.files if k[0]=='p'}
for k in('1997','1998'):
    P[k]=np.load(f'profm_{k}.npy'); q=(off>60)&(off<230); s=np.abs(np.gradient(P['2016'],axis=1))<.05; dz=(P[k]-P['2016'])[:,q][s[:,q]]; dz=dz[np.abs(dz)<1.2]; P[k]-=np.median(dz); print(k,np.median(dz))
K=['1997','1998','2010u','2014','2016','2023'];T=np.array([1997.78,1998.30,2009.8,2014.7,2016.35,2023.8])
def smooth(a): return median_filter(a,3)
top=np.full(n,np.nan);xt=np.full(n,np.nan);zc=np.full(n,np.nan);X=np.full((n,len(K)),np.nan)
for i in range(n):
    # terrain-only reference: 2023/2016 surfaces are bare earth
    h=P['2016'][i]; h=np.where(np.isfinite(h),h,P['2023'][i])
    if np.isfinite(h).sum()<200: continue
    h=gaussian_filter1d(np.nan_to_num(h,nan=0),1.5)
    # crest: first point above 7 m where next 12 m gains < 25 %
    for j in range(100,len(off)-14):
        if h[j]>7 and (h[j+12]-h[j])<.25*12 and (h[j]-h[j-12])>.3*12 or (h[j]>7 and h[j+12]-h[j]<1 and h[j]-h[j-15]>3): top[i]=h[j];xt[i]=off[j];break
    if np.isnan(top[i]): continue
    toe=4.0; zc[i]=min(toe+.75*(top[i]-toe),30)
    for m,k in enumerate(K):
        p=P[k][i]
        lo=np.nonzero((off>-90)&(p>zc[i]))[0]
        if len(lo)==0: continue
        j=lo[0]
        if j==0 or not np.isfinite(p[j-1]): continue
        X[i,m]=off[j]-(p[j]-zc[i])/(p[j]-p[j-1])
np.savez('edge.npz',top=top,xt=xt,zc=zc,X=X,T=T)
N=4177200-z['r']
ret=X-X[:,:1]
print('valid',np.isfinite(top).sum(),np.isfinite(ret).sum(0))
for a in range(0,n,20):
    s=slice(a,a+20);print(a,int(N[a]),'top',np.nanmedian(top[s]).round(0) if np.isfinite(top[s]).any() else None,np.nanmedian(ret[s],0).round(1),'max23',np.nanmax(ret[s,-1]) .round(1)if np.isfinite(ret[s,-1]).any() else None)
print('stable rock', [ (np.nanmedian(ret[400:460,m]).round(2), np.nanpercentile(ret[400:460,m],[16,84]).round(1)) for m in range(6)], np.nanmedian((X-X[:,3:4])[400:460],0))
