exec(open('/tmp/w/ext.py').read().split("Y0=np.r_")[0])
from scipy.ndimage import gaussian_filter1d
exec("Y0=np.r_"+open('/tmp/w/ext.py').read().split("Y0=np.r_")[1].split("yr=np.arange")[0])
yr=np.arange(2016,2201);OUT={}
HF=.0015 # m/yr around 2000
def rates(n,p,r,s):  # yearly multiple of the long-term rate, never below 1
    o=np.zeros(len(r));x=0
    for i in range(len(r)):
        v=r[i]*1000
        if n=='rate power':q=(v/p[0])**p[1]
        elif n=='rate linear':q=p[0]+p[1]*v
        elif n=='rate damped':q=(v/p[0])**p[1]/(1+x/abs(p[2]))
        elif n=='amount balance':q=p[0]+p[1]*s[i]-p[2]*x/100
        else:q=p[0]+p[1]*s[i]**p[2]
        q=max(1,q);x+=q;o[i]=q
    return o
sc=lambda k,h:None
for k in ST:
    v=np.array(ST[k]);a,b,c=NO[k];d=(c-b)/(b-a)*(v[-1]-v[8]);r1=(v[-1]-v[-3])/20;q=(d-r1*50)/2500;x=np.arange(10,51,10)
    full=np.r_[v,v[-1]+r1*x+q*x*x];yy=np.r_[Y0,np.arange(2160,2201,10)]
    g=np.arange(2000,2201);z=PchipInterpolator(yy,full)(g)*.3048;r=np.gradient(z);r=np.convolve(np.pad(r,12,mode='edge'),np.ones(25)/25,'valid')
    r=r[16:];s_=z[16:]-z[16];C=[np.r_[0,np.cumsum(rates(n,p,r,s_))[:-1]] for n,_,p in P];C=np.array(C)
    print(k,'SLR 2200',full[-1].round(1),'rates mm/yr',(r[[7,34,84,134,184]]*1000).round(1))
    for (n,_,_),c_ in zip(P,C):print('   ',n.ljust(16),c_[[28,53,84,134,184]].round())
    m=np.mean(C,0);print('    mean',m[[28,53,84,134,184]].round(),'median',np.median(C,0)[[28,53,84,134,184]].round())
    # Monte Carlo: which model form (constant pace included), and USGS's own 95% band on inputs
    rng=np.random.default_rng(3);AL=np.vstack([C,yr-2016.]);pick=rng.integers(0,6,20000);
    G=C.mean(0);sd=.10;mult=np.exp(rng.normal(0,sd,20000))
    MC=AL[pick]*mult[:,None];lo,hi=np.percentile(MC,[5,95],0);print('    5-95',lo[[84,134,184]].round(),hi[[84,134,184]].round())
    OUT[k]=dict(C=C,lo=lo,hi=hi,slr=full[1:])
co=json.load(open('/tmp/w/coast_now.json')) if 0 else json.load(open('/home/user/pacifica-3d/coast.json'));T=co['tr'];M=721
E50=np.mean([run(f,p)[1] for _,f,p in P])
pv=np.array(T['pv'],bool);bld=[(i,d) for i,d in co['bld']]
print('bld dist max',max(d for _,d in bld),len(bld))
for m in('none','hold'):
  for k in('low','mid','high'):
    u=np.array(T['u'][m][k]);C=OUT[k]['C'];G=np.mean(C,0);base=G[7.8.__int__()]+.8
    if k=='low':u=u*G[84]/E50
    f=lambda j,W=None:u*(((W if W is not None else G)[j]-7.8)/G[84])
    def st(D,a,b):
        w=pv[a:b];return np.mean(D[a:b][w])*3.281
    r=[]
    for j in(34,84,134,184):
        D=f(j);r.append((yr[j],'Pac',round(st(D,M+50,M+257)),'Fun',round(st(D,10,120)),'max',round(D[pv].max()*3.281),'bld',sum(pv[i] and D[i]>=max(d,1) for i,d in bld)))
    print(m,k,*r,sep='\n   ')
    for j in(84,134,184):print('     range',yr[j],round(st(f(j,OUT[k]['lo']),M+50,M+257)),round(st(f(j,OUT[k]['hi']),M+50,M+257)))
import pickle;pickle.dump(OUT,open('/tmp/w/OUT.pkl','wb'));print('E50',E50)
