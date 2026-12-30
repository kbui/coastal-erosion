import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator
c,rw=2970,403;R=130
S={k:np.load(f'/tmp/d/dem_{f}.npy')[rw-R:rw+R,c-200:c+R] for k,f in(('2009','2010usace'),('2014','2014'),('2016','2016'),('2023','2023'),('ccc','2010ccc'))}
S={k:np.where(v<-9000,np.nan,v) for k,v in S.items()}
C,Q=np.meshgrid(np.arange(c-200,c+R)+.5,np.arange(rw-R,rw+R)+.5)
for k in('1997','1998'):
    p=np.load(f'/tmp/d/med_{k}.npy');X=p[:,0]-541800-1.6;Y=4168800-p[:,1];m=(abs(X-c)<260)&(abs(Y-rw)<180);S[k]=LinearNDInterpolator(np.c_[X[m],Y[m]],p[m,2]-.55)(C,Q);print(k,m.sum())
o=[]
for k in('1997','2009','2014','2016','2023'):
    a=S[k];gy,gx=np.gradient(a);h=np.nan_to_num((0.7*gx+.5*gy+1)/np.sqrt(1+gx**2+gy**2)/1.35);im=np.repeat(np.clip(h*200+30,0,255)[...,None],3,2);im[R-2:R+3,198:203]=[255,0,0];im[380-rw+R:383-rw+R,3014-c+200:3017-c+200]=[0,200,255];o.append(im)
for a,b in(('1997','2009'),('2009','2016'),('2016','2023')):
    d=S[b]-S[a];im=np.full(d.shape+(3,),255.);im[...,1]=im[...,2]=np.clip(255+np.nan_to_num(d)*30,0,255);up=np.nan_to_num(d)>0;im[up]=np.stack([np.clip(255-np.nan_to_num(d)[up]*30,0,255)]*2+[np.full(up.sum(),255)],1);im[R-2:R+3,198:203]=[0,0,0];o.append(im)
    n=(np.hypot(C-c,Q-rw)<80);q=np.where(n&(np.abs(d)>.5),d,0);print(a,b,'net m3 within 80 m of pin',round(np.nansum(q)),'loss',round(np.nansum(np.minimum(q,0))),'cov',np.isfinite(d[n]).mean().round(2),'max lowering',np.nanmin(np.where(n,d,np.nan)).round(1))
Image.fromarray(np.vstack([np.hstack(o[:4]),np.hstack(o[4:])]).astype('u1')).save('g.png')
