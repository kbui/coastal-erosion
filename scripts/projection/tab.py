import pickle,json,numpy as np
O=pickle.load(open('/tmp/w/OUT.pkl','rb'));E50=59.7296;p='/home/user/pacifica-3d/coast.json'
Y=[2023.8]+list(range(2030,2101,10))+[2125,2150,2175,2200];yr=np.arange(2016,2201);dec=list(range(2030,2201,10))
import shutil,os
if not os.path.exists('/tmp/w/coast_v5.json'):shutil.copy(p,'/tmp/w/coast_v5.json')
co=json.load(open('/tmp/w/coast_v5.json'));T=co['tr'];M=721;pv=np.array(T['pv'],bool)
old=co['bld'];n=json.load(open('/tmp/w/bl_n.json'));q=json.load(open('/tmp/w/bl_p.json'))
new=[[i,d] for i,d in n if i<M+3]+[[i+M,d] for i,d in q if i>=3]
chk=sorted(map(tuple,[x for x in new if x[1]<340]))==sorted(map(tuple,old));print('buildings',len(old),'->',len(new),'same within 340 m',chk);assert chk
SH={};
for k,o in O.items():
    G=np.median(o['C'],0);f=lambda W:[round(float((np.interp(y,yr,W)-np.interp(2023.8,yr,G))/G[84]),4) for y in Y]
    SH[k]=dict(m=f(G),lo=f(np.minimum(o['lo'],G)),hi=f(np.maximum(o['hi'],G)),slr=[round(float(np.interp(y,dec,o['slr'])),1) for y in Y[1:]])
    if k=='low':
        for m in T['u']:T['u'][m]['low']=[round(v*G[84]/E50,1) for v in T['u'][m]['low']]
SH={k:{a:[0]+b[1:] if a in('m','lo','hi') else b for a,b in v.items()} for k,v in SH.items()}
co['proj']=SH;co['bld']=[[i,d] for i,d in new if pv[i]];json.dump(co,open(p,'w'),separators=(',',':'))
print(json.dumps(SH));F=3.281
for m in('none','hold'):
    for k in SH:
        u=np.array(T['u'][m][k])
        for y in(2050,2100,2150,2200):
            j=Y.index(y);z=lambda a,b,c:round(np.mean((u*SH[k][c][j])[a:b][pv[a:b]])*F);D=u*SH[k]['m'][j]
            print(m,k,y,'Pac',z(M+50,M+257,'m'),(z(M+50,M+257,'lo'),z(M+50,M+257,'hi')),'Fun',z(10,120,'m'),(z(10,120,'lo'),z(10,120,'hi')),'bld',sum(D[i]>=max(d,1) for i,d in co['bld']),'maxm',D[pv].max().round())
