import numpy as np,json,io,contextlib
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
with contextlib.redirect_stdout(io.StringIO()):exec(open('/tmp/w/fit.py').read())
FORMS=[('rate power',f_pow,[2,.5]),('rate linear',f_lin,[.7,.05]),('rate damped',f_powdamp,[2,.6,300]),('amount balance',f_amt,[1,1,.3]),('amount',f_amt2,[1,1,1])]
P=[(n,f,least_squares(lambda p:(run(f,p)-med)/med,p0).x) for n,f,p0 in FORMS]
Y0=np.r_[2000,np.arange(2030,2151,10)]
ST={'low':[0,.4,.5,.6,.8,1,1.2,1.4,1.6,1.8,2,2.2,2.4,2.6],'mid':[0,.4,.6,.8,1.1,1.4,1.8,2.4,3.1,3.8,4.4,4.9,5.4,6.0],'high':[0,.4,.8,1.3,2,2.9,4.1,5.3,6.5,7.8,9,9.9,10.8,11.7]}
NO={'low':(.5,.73,.95),'mid':(1.,1.8,2.8),'high':(2.,4.3,7.5)}
yr=np.arange(2016,2201);E={};SL={}
for k in ST:
    v=np.array(ST[k]);a,b,c=NO[k];d=(c-b)/(b-a)*(v[-1]-v[8]);r1=(v[-1]-v[-3])/20;e=v[-1]+d
    alt=v[-1]+r1*50
    print(k,'2150',v[-1],'ft; 2200 NOAA-shaped',round(e,1),' straight line',round(alt,1),' NOAA 2017 raw increment',round(v[-1]+(c-b)*3.281,1))
    # decade values 2160..2200: quadratic leaving 2150 at the recent pace
    q=(d-r1*50)/2500;x=np.arange(10,51,10);full=np.r_[v,v[-1]+r1*x+q*x*x];yy=np.r_[Y0,np.arange(2160,2201,10)];SL[k]=full[1:]
    W=np.polyfit((yy-2100)/100,full,6,w=np.r_[5,np.ones(len(yy)-1)]);s_=np.polyval(W,(yr-2100)/100)*.3048;rt=np.gradient(s_);S0=s_-s_[0]
    print('  smooth max err ft',np.abs(np.polyval(W,(yy-2100)/100)-full).max().round(2),'rate mm/yr',dict(zip([2023,2050,2100,2150,2200],(rt[[7,34,84,134,184]]*1000).round(1))))
    o=[]
    for n,f,p in P:
        cum=np.array([f(p,rt[:i],S0[:i]) if i else 0 for i in range(len(yr))]);o.append(cum)
    o=np.array(o);E[k]=o
    for (n,_,_),c_ in zip(P,o):print('   ',n.ljust(16),c_[[28,53,84,134,184]].round())
    print('    constant       ',(yr-2016)[[28,53,84,134,184]])
np.savez('/tmp/w/E.npz',yr=yr,**{'E_'+k:E[k] for k in E},**{'S_'+k:SL[k] for k in SL})
u=run(P[3][1],P[3][2]);print('ensemble at USGS .5m (2069)',np.mean([run(f,p)[1] for _,f,p in P]))
