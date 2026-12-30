import numpy as np
from scipy import ndimage as nd
x0,x1,y0,y1=2700,3400,0,1400
D={k:np.load(f'/tmp/d/dem_{f}.npy')[y0:y1,x0:x1].astype(float) for k,f in(('a','2010usace'),('b','2016'),('c','2023'))}
z=np.load('/tmp/d/prof.npz');xe=np.load('/tmp/d/ret.npz')['xe'];x,r,nx,nr=(z[k] for k in('x','r','nx','nr'))
C,Q=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
from scipy.spatial import cKDTree
t=cKDTree(np.c_[x,r]);_,I=t.query(np.c_[C.ravel(),Q.ravel()]);I=I.reshape(C.shape)
inl=(C-x[I])*nx[I]+(Q-r[I])*nr[I]-xe[I]
A=nd.gaussian_filter(D['a'],2);s=np.hypot(*np.gradient(A))
d=D['c']-D['a'];ok=np.isfinite(d)&(inl>40)&(inl<400)&(s>.5)&(D['a']>5)
low=nd.binary_opening(d<-1)
for n,(px,py) in dict(pin_pipe=(2985,385),pipe27=(2914,230)).items():
    m=ok&(np.hypot(C-px,Q-py)<60);print(n,'steep m2',m.sum(),'share lowered>1m',round((low&m).sum()/m.sum(),3),'loss m3/m2',round((-d*(low&m)).sum()/m.sum(),3))
m=ok&(np.hypot(C-2985,Q-385)>100)&(np.hypot(C-2914,Q-230)>90)
print('elsewhere',m.sum(),round((low&m).sum()/m.sum(),3),round((-d*(low&m)).sum()/m.sum(),3))
# random 60 m discs
rng=np.random.default_rng(1);yy,xx=np.nonzero(m);v=[]
for j in rng.choice(len(yy),400):
    q=ok&(np.hypot(C-C[yy[j],xx[j]],Q-Q[yy[j],xx[j]])<60)
    if q.sum()>2000:v.append((-d*(low&q)).sum()/q.sum())
v=np.array(v);print('discs',len(v),np.percentile(v,[50,90,95,100]).round(3))
# near-edge comparison
ret=np.load('/tmp/d/ret.npz')['ret'][:,5]*3.281
near=np.zeros(len(ret),bool)
for i in(156,177,220):near[i-3:i+4]=1
R=np.arange(len(ret));rg=(R>=130)&(R<250)
print('near',np.nanmean(ret[rg&near]),'else',np.nanmean(ret[rg&~near]),np.isfinite(ret[rg&near]).sum(),np.isfinite(ret[rg&~near]).sum())
import json
print(json.dumps([ (i,None if np.isnan(ret[i]) else int(ret[i])) for i in range(140,240)]))
