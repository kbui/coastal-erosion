import re
s=open('build_n.py').read();s=s[:s.index("u=lambda a:a-A0")];exec(s)
import urllib.request,io;from PIL import Image
enc=lambda a:base64.b64encode(zlib.compress(a.tobytes(),9)).decode()
for k in G:G[k]=np.vstack([G[k][:8400],np.where(np.load(f'/tmp/d/dem_{k}.npy')<-9000,np.nan,np.load(f'/tmp/d/dem_{k}.npy'))])
st=16;ys=np.arange(1300,17995,st);xs=np.arange(5,3695,st);C,Rr=np.meshgrid(xs,ys)
base=G['2023'];
v=base[np.ix_(ys,xs)].copy();b14,bc=G['2014'][np.ix_(ys,xs)],G['coned'][np.ix_(ys,xs)]
v=np.where(np.isnan(v)|(v<1.3),bc,v);v=np.where(np.isnan(v),b14,v);nan=np.isnan(v)
lo,la=fw.transform(541800+C,4177200-Rr);zz=13;X=(lo+180)/360*2**zz;Y=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*2**zz;t=np.zeros_like(v)
for tx in np.unique(X.astype(int)):
    for ty in np.unique(Y.astype(int)):
        im=np.array(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zz}/{tx}/{ty}.png').read())).convert('RGB')).astype(float);h=im[...,0]*256+im[...,1]+im[...,2]/256-32768
        m=(X.astype(int)==tx)&(Y.astype(int)==ty);t[m]=map_coordinates(h,[((Y-ty)*256)[m],((X-tx)*256)[m]],order=1,mode='nearest')
v=np.where(nan,t,v);print('nan',nan.mean())
# full road/building sets for the overview
aff=Affine.translation(xs[0]-8,ys[0]-8)*Affine.scale(st)
road=rasterize([(g.buffer(3),1) for g,ww in rd if ww>=10],out_shape=v.shape,transform=aff,dtype='uint8',fill=0)
P2=[]
for b in BJ:
    g=shape(b['g']);g=stf(loc,shapely.force_2d(g));P2.append((g,1))
den=rasterize(P2,out_shape=(v.shape[0]*3,v.shape[1]*3),transform=Affine.translation(xs[0]-8,ys[0]-8)*Affine.scale(st/3),dtype='uint8',fill=0).reshape(v.shape[0],3,v.shape[1],3).mean((1,3))
cls=np.where(road>0,200,np.round(den*100)).astype('uint8')
json.dump(dict(w=v.shape[1],h=v.shape[0],step=st,x0=int(xs[0]),y0=int(ys[0])-8400,M=M,z=enc(np.round(v*20).astype(np.int16)),cls=enc(cls),tr=tr,bld=ex),open('/home/user/pacifica-3d/coast.json','w'),separators=(',',':'))
print(v.shape)
