import re
s=open('/tmp/d/cmpc.py').read().split("out={}")[0].replace('4168800','4177200').replace('b[3]<37.58 or b[1]>37.668','b[3]<37.66 or b[1]>37.75').replace("'ccal/","'/tmp/d/ccal/")
exec(s)
import numpy as np
for f in('1929_1935','1988_2002'):
    L=load(f'/tmp/d/ccal/cencal{f}.shp');print(f,len(L),{(a[1],a[2]) for a in L})
    e=np.full(n,np.nan)
    for i in range(n):
        ray=LineString([(x[i]-200*nx[i],r[i]-200*nr[i]),(x[i]+300*nx[i],r[i]+300*nr[i])]);d=[]
        for g,_,_ in L:
            t=ray.intersection(g);d+=[(p.x-x[i])*nx[i]+(p.y-r[i])*nr[i] for p in getattr(t,'geoms',[t]) if p.geom_type=='Point']
        if d:e[i]=min(d)
    for a in range(140,n,30):q_=(e-(xe-ret[:,5]))[a:a+30];print(a,np.isfinite(q_).sum(),np.nanmedian(q_).round(0),np.nanmin(q_).round(0) if np.isfinite(q_).any() else None,end=' | ')
    print()
G=Transformer.from_crs(6318,6339,always_xy=True).transform
c=open('/tmp/d/km/LetItGoBas/doc.kml',errors='ignore').read().split('<Placemark')[1:];o=[]
for a in c:
    q_=re.search(r'<coordinates>\s*([-\d.]+),([-\d.]+)',a);lo,la=float(q_[1]),float(q_[2])
    if 37.66<la<37.74 and lo<-122.48:
        X,Y=G(lo,la);X-=541800;Y=4177200-Y;i=int(np.argmin(np.hypot(x-X,r-Y)));o.append((i,round((X-x[i])*nx[i]+(Y-r[i])*nr[i]),None if np.isnan(xe[i]) else round(xe[i]),re.search(r'hist_ER">([^<]*)',a)[1]))
print(sorted(o))
