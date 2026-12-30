import json,numpy as np
T=json.load(open('/home/user/pacifica-3d/coast.json'))['tr'];M=721;F=3.281
g=lambda a:np.array([np.nan if v is None else v for v in a],float)
e29=g(T['e29']);edge=g(T['edge']);r5=g(T['ret'][5]);e97=edge-r5;a,b=M+50,M+257
h=(e97-e29)/68.1;w=np.isfinite(h)&np.isfinite(r5);w[:a]=0;w[b:]=0;h=np.maximum(h,0)
from scipy.ndimage import gaussian_filter1d
print('n',w.sum(),'1929-97 ft/yr',np.mean(h[w])*F,'1997-23 ft/yr',np.mean(r5[w])/26*F,'pred 97-23 ft',np.mean(h[w])*26*F,'obs',np.mean(r5[w])*F)
def sm(v,s):
    o=np.where(w,v,0);k=w*1.;return gaussian_filter1d(o,s)/np.maximum(gaussian_filter1d(k,s),1e-6)
for s in(0,10,20):
    P,O=(h*26,r5) if s==0 else (sm(h*26,s),sm(r5,s));d=(P-O)[w]*F;print('smooth',s,'MAE ft',np.abs(d).mean().round(1),'rel',(np.abs(d).mean()/np.mean(r5[w])/F).round(2),'r',np.corrcoef(P[w],O[w])[0,1].round(2))
