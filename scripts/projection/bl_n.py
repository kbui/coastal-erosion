import os;os.chdir('/tmp/n')
L=open('build_n.py').read().split('\n');i=[k for k,l in enumerate(L) if l.startswith('ex=')][0]
exec('\n'.join(L[:i]));json.dump([[int(i),round(d,1)] for i,d in bd if i<M+3 and valid[i] and -25<d<900],open('/tmp/w/bl_n.json','w'));print('n ok',len(bd))
