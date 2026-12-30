import json,runpy,numpy as np,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):g=runpy.run_path('/tmp/w/an.py')
P=[]
for p,d in g['P']:
    if p[:,1].min()>9500 or str(d['DD_NOTES']).upper().startswith('DUMMY') or d['ID'].startswith('FUT'):continue
    op=1 if str(d['OPEN_CHNL']).lower()=='yes' or str(d['GUTTER']).lower()=='yes' or d['PipeFnlT'] in('Gutter','Open Channel') else 0
    P.append([op,int(d['DIAMETER'] or 0),[round(float(v)) for q in p for v in q]])
skip={'SD198801','SD416','SD415','SD796','SD1063','SD735','SD736','SD205301','SD168901','SD2299A','SD2054','SD396','SD394','SD1690','SD462','SD222201','SD222101','SD1852','SD1904','SD423'}
O=[[round(o['x'],1),round(o['y'],1),int(o['dia']),o['id']] for o in g['O'] if o['id'] not in skip and o['note']!='PRIVATE' and not o['id'].startswith('FUT')]
json.dump(dict(p=P,o=O),open('/home/user/pacifica-3d/drains.json','w'),separators=(',',':'));print(len(P),sum(q[0] for q in P),len(O),O)
c=np.concatenate([np.array(q[2]).reshape(-1,2) for q in P]);print(c.min(0),c.max(0))
# ravine by stop
D={k:np.load(f'/tmp/d/dem_{f}.npy')[300:470,2895:3120].astype(float) for k,f in(('a','2010usace'),('14','2014'),('16','2016'),('23','2023'))}
from scipy import ndimage as nd
b={'14':-.07,'16':.03,'23':.02}
for k in b:
    d=D[k]-b[k]-D['a'];m=nd.binary_opening(d<-1);print(k,'yd3',round((-d*m).sum()*1.308),'max ft',round(d[m].min()*3.281),'gain',round(d[d>1].sum()*1.308))
