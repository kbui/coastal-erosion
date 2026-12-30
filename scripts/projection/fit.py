import numpy as np
from scipy.optimize import least_squares
R=np.load('/tmp/w/cos.npy');la,h,Y=R[:,0],R[:,1],R[:,2:]
S=np.array([25,50,75,92,100,125,150,175,200,250,300,500])/100
ok=h>.1;Q=(Y/h[:,None])[ok];med=np.nanmedian(Q,0);pac=(la>37.636)&(la<37.6635)&(h>.1);fun=(la>37.708)&(h>.1)
print('eq yrs Pacifica N',np.nanmedian(Y[pac]/h[pac,None],0).round(),pac.sum());print('Funston',np.nanmedian(Y[fun]/h[fun,None],0).round(),fun.sum())
# SLR curve: quadratic from 2000, reaching .25/.50/.75/.93 m at 2044/2069/2088/2100
t=np.array([44,69,88,100.]);s=np.array([.25,.5,.75,.93]);A=np.c_[t,t**2];c=np.linalg.lstsq(A,s,rcond=None)[0];print('curve',c,A@c)
a0=c[0]
yrs=np.arange(2016,2100)  # euler 1 yr
def curve(k):
    if S[k]<=.925:return a0,c[1],[2044,2069,2088,2100][k]
    return a0,(S[k]-a0*100)/1e4,2100
CV=[curve(k) for k in range(12)]
def run(f,p):
    o=[]
    for a,b,e in CV:
        y=np.arange(2016,e);T=y-2000.;o.append(f(p,a+2*b*T,a*T+b*T*T-(a*16+b*256)))
    return np.array(o)
def f_pow(p,r,s):return np.sum((r*1000/p[0])**p[1])
def f_lin(p,r,s):return np.sum(p[0]+p[1]*r*1000)
def f_powdamp(p,r,s):  # response to rate, damped as retreat widens the platform
    q=(r*1000/p[0])**p[1];x=0
    for v in q:x+=v*(1+x/abs(p[2]))**-1
    return x
def f_amt(p,r,s):  # depends on amount of rise minus own retreat (geometry catches up)
    x=0
    for v in s:x+=max(0,p[0]+p[1]*v-p[2]*x/100)
    return x
def f_amt2(p,r,s):return np.sum(p[0]+p[1]*s**p[2])
def f_ratelag(p,r,s): # rate relative to its own scenario, no time dependence
    x=0;w=p[2];m=r[0]*1000
    for v in r*1000:
        m+=(v-m)/max(1,abs(w));x+=p[0]*m**p[1]
    return x
for n,f,p0 in(('power rate',f_pow,[2,.5]),('linear rate',f_lin,[.7,.05]),('power rate + damping',f_powdamp,[2,.6,300]),('amount - retreat',f_amt,[1,1,.3]),('amount',f_amt2,[1,1,1]),('lagged power',f_ratelag,[.4,.5,10])):
    q=least_squares(lambda p:(run(f,p)-med)/med,p0);m=run(f,q.x);print(f'{n:22s}',q.x.round(3),'rms%',(100*np.sqrt(np.mean(((m-med)/med)**2))).round(1),m.round());
print(' '*22,'USGS median',med.round())
