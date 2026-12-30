import csv,io,sys,re,urllib.request,laspy,numpy as np,time,concurrent.futures as C
from laspy.copc import Bounds
from pyproj import Transformer
i,n=sys.argv[1],sys.argv[2]
B="https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/%s/"%i
t=urllib.request.urlopen(B+f"minmax_{n}_m{i}.csv").read().decode();print(t[:300])
bb=(-122.5265,37.585,-122.484,37.668);hit=[]
for l in t.splitlines()[1:]:
    nm=l.split(',')[0]; v=[float(x) for x in re.findall(r'-?\d+\.\d+(?:e[-+]?\d+)?',l[len(nm):].replace('float64',''))]
    if len(v)>=4 and v[0]<545500 and v[1]>541800 and v[2]<4168800 and v[3]>4159200: hit.append(nm)
bb=(541800,4159200,545500,4168800)
print(hit)
T=Transformer.from_crs(6318,6339,always_xy=True)
def f(nm):
    nm=re.sub(r'.*/','',nm);nm=re.sub(r'(\.copc)?\.la[sz]$','',nm)+'.copc.laz'
    try:
        with laspy.CopcReader.open(B+nm) as r:
            p=r.query(bounds=Bounds(np.array(bb[:2]),np.array(bb[2:])))
            if len(p)==0:return nm,None,r.header.parse_crs()
            return nm,np.c_[np.asarray(p.x),np.asarray(p.y),np.asarray(p.z),np.asarray(p.classification),np.asarray(p.return_number)],None
    except Exception as e:return nm,None,repr(e)[:200]
al=[]
with C.ThreadPoolExecutor(8) as e:
    for nm,p,x in e.map(f,hit):
        print(nm,None if p is None else (p.shape,p[:,2].min(),p[:,2].max(),np.unique(p[:,3],return_counts=True)),x)
        if p is not None:al.append(p)
p=np.vstack(al);x,y=p[:,0],p[:,1];np.save(f'pts_{n[:4]}.npy',np.c_[x,y,p[:,2:4]]);print(len(p))
