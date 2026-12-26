import json,math,numpy as np,sys
from align import load_osm,load_tum,nn,rot
def raster(P,origin,cell,n):
    g=np.zeros((n,n),np.float32)
    ij=((P-origin)/cell).astype(int)
    ok=(ij[:,0]>=0)&(ij[:,0]<n)&(ij[:,1]>=0)&(ij[:,1]<n)
    g[ij[ok,1],ij[ok,0]]=1
    return g
def blur(g,k=3):
    F=np.fft.rfft2(g);n=g.shape[0]
    fy=np.fft.fftfreq(n)[:,None];fx=np.fft.rfftfreq(n)[None,:]
    return np.fft.irfft2(F*np.exp(-(fx**2+fy**2)*(2*math.pi*k)**2/2),s=g.shape)
name,fn,osmfn,lat0,lon0=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5])
only=sys.argv[6] if len(sys.argv)>6 else None
osm,kx,ky=load_osm(osmfn,lat0,lon0);tum,w=load_tum(fn)
# densify tum
def dens(P):
    out=[]
    for a,b in zip(P,np.vstack([P[1:],P[:1]])):
        L=np.hypot(*(b-a));n=max(1,int(L/4))
        for i in range(n):out.append(a+(b-a)*i/n)
    return np.array(out)
tumd=dens(tum)
cell=8.0;n=1024;origin=np.array([-n*cell/2,-n*cell/2])
Go=blur(raster(osm,origin,cell,n),1.5);Fo=np.fft.rfft2(Go)
best=None
for mir in (1,-1):
    T0=tumd*np.array([1,mir]);T0=T0-T0.mean(0)
    for deg in range(0,360,2):
        P=T0@rot(math.radians(deg)).T
        Gt=blur(raster(P,origin+0,cell,n)*1.0,1.5)
        # shift so tum raster is centered at origin => correlate
        C=np.fft.irfft2(Fo*np.conj(np.fft.rfft2(Gt)),s=(n,n))
        k=np.unravel_index(C.argmax(),C.shape);s=C[k]
        if best is None or s>best[0]:
            dy,dx=k;
            if dy>n//2:dy-=n
            if dx>n//2:dx-=n
            best=(s,mir,deg,np.array([dx*cell,dy*cell]))
print('coarse',best[:3],best[3])
s,mir,deg,sh=best
X=(tum*np.array([1,mir]) -(tum*np.array([1,mir])).mean(0))@rot(math.radians(deg)).T+sh
for it in range(60):
    S=X[::2];i,d=nn(S,osm);keep=d<max(np.percentile(d,70),6)
    A=S[keep];B=osm[i[keep]];ca,cb=A.mean(0),B.mean(0)
    H=(A-ca).T@(B-cb);U,_,Vt=np.linalg.svd(H);Rm=Vt.T@U.T
    if np.linalg.det(Rm)<0:Vt[1]*=-1;Rm=Vt.T@U.T
    X=(X-ca)@Rm.T+cb
i,d=nn(X[::3],osm);print('final mean err',d.mean(),'median',np.median(d),'p80',np.percentile(d,80),'max',d.max())
lat=lat0+X[:,1]/ky;lon=lon0+X[:,0]/kx
json.dump({'name':name,'mir':mir,'width':w,'lat':lat.tolist(),'lon':lon.tolist(),'x':X[:,0].tolist(),'y':X[:,1].tolist()},open(name+'_geo.json','w'))
