import json,math,time,urllib.request,numpy as np
from stitch import chain
R=6371000.0
def loc(lat0,lon0):
    return math.radians(1)*R*math.cos(math.radians(lat0)),math.radians(1)*R
def area(P):  # P list of (x,y), >0 = counter-clockwise
    a=0
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):a+=x0*y1-x1*y0
    return a/2
def resample(P,step):
    out=[P[0]];acc=0
    P=P+[P[0]]
    for a,b in zip(P,P[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        d=step-acc
        while d<=L:
            t=d/L;out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,))
            d+=step
        acc=L-(d-step)
    return out
def latlon_resample(pts,step):
    # pts: list of (lat,lon); resample by ~step meters in local metric
    lat0=sum(p[0] for p in pts)/len(pts);lon0=sum(p[1] for p in pts)/len(pts)
    kx,ky=loc(lat0,lon0)
    xy=[((p[1]-lon0)*kx,(p[0]-lat0)*ky) for p in pts]
    xy2=resample(xy,step)
    return [(lat0+y/ky,lon0+x/kx) for x,y in xy2],lat0,lon0,kx,ky
def elev(pts):
    out=[]
    for i in range(0,len(pts),100):
        chunk=pts[i:i+100];q='|'.join(f'{a:.6f},{b:.6f}' for a,b in chunk)
        for tr in range(5):
            try:
                r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.opentopodata.org/v1/srtm30m?locations='+q,headers={'User-Agent':'racing-game-prototype/1.0'}),timeout=60))
                out+=[x['elevation'] if x['elevation'] is not None else float('nan') for x in r['results']];break
            except Exception as e:
                print('retry',e);time.sleep(3)
        time.sleep(1.2)
    return out
def smooth_periodic(v,w):
    v=np.array(v,float)
    # fill nan
    for i in range(len(v)):
        if math.isnan(v[i]):v[i]=v[i-1]
    k=np.ones(w)/w;ext=np.concatenate([v[-w:],v,v[:w]])
    return np.convolve(ext,k,'same')[w:-w]
tracks={}
# --- TUM aligned
for key,fn,clockwise in [('spa','spa_geo.json',True),('interlagos','sp_geo.json',False),('nurb_gp','nr_geo.json',True)]:
    g=json.load(open(fn));pts=list(zip(g['lat'],g['lon']))
    lat0,lon0=sum(g['lat'])/len(pts),sum(g['lon'])/len(pts);kx,ky=loc(lat0,lon0)
    xy=[((b-lon0)*kx,(a-lat0)*ky) for a,b in pts]
    ar=area(xy);isCW=ar<0
    print(key,'area sign CW' if isCW else 'CCW','wanted CW' if clockwise else 'wanted CCW')
    if isCW!=clockwise:pts=[pts[0]]+pts[:0:-1]
    tracks[key]=(pts,g['width'])
# --- Le Mans
lm=json.load(open('lemans_poly.json'));pts=[(p['lat'],p['lon']) for p in lm]
if pts[0]==pts[-1]:pts=pts[:-1]
lat0=sum(p[0] for p in pts)/len(pts);lon0=sum(p[1] for p in pts)/len(pts);kx,ky=loc(lat0,lon0)
xy=[((b-lon0)*kx,(a-lat0)*ky) for a,b in pts]
if area(xy)>0:pts=pts[::-1]   # clockwise
sf=(47.9498718,0.2075404);bi=min(range(len(pts)),key=lambda i:(pts[i][0]-sf[0])**2+((pts[i][1]-sf[1])*0.67)**2)
pts=pts[bi:]+pts[:bi];tracks['lemans']=(pts,14.0)
# --- Nordschleife
d=json.load(open('osm_nord.json'));ws=[]
bad=('Boxengasse','Sprint','Rallycross','Anbindung','T13','Müllenbach','Variante','Kart','Quartermile','NGK','Ford','Schumacher','Goodyear','Rallye','GP')
sel=[];names=[]
for e in d['elements']:
    t=e.get('tags',{});n=t.get('name','') or ''
    if (t.get('access')=='private' or 'Nordschleife' in n) and not any(b in n for b in bad):sel.append(e['geometry']);names.append(n)
c,rest=chain(sel)
pts=[(p['lat'],p['lon']) for p in c]
# find hatzenbach / tiergarten positions
def way_mid(name):
    for e in d['elements']:
        if e.get('tags',{}).get('name')==name:
            g=e['geometry'][len(e['geometry'])//2];return (g['lat'],g['lon'])
def near(p):return min(range(len(pts)),key=lambda i:(pts[i][0]-p[0])**2+(pts[i][1]-p[1])**2)
ih,it=near(way_mid('Hatzenbach')),near(way_mid('Tiergarten'))
print('nord chain',len(pts),'hatz',ih,'tier',it)
if ih>it:pts=pts[::-1]
ih,it=near(way_mid('Hatzenbach')),near(way_mid('Tiergarten'));print('after',ih,it,len(pts))
tracks['nordschleife']=(pts,14.0)
out={}
for key,(pts,w) in tracks.items():
    rp,lat0,lon0,kx,ky=latlon_resample(pts,8.0)
    ep,_,_,_,_=latlon_resample(pts,30.0)
    e=elev(ep);es=smooth_periodic(e,5 if len(ep)<400 else 5)
    es=es-es[0]
    xy=[((b-lon0)*kx,(a-lat0)*ky) for a,b in rp]
    L=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(xy,xy[1:]+xy[:1]))
    print(key,'pts',len(xy),'len',round(L),'elev range',round(es.min(),1),round(es.max(),1),'width',round(w,1))
    out[key]={'lat0':lat0,'lon0':lon0,'kx':kx,'ky':ky,'width':round(w,1),'len':round(L),'xy':[[round(x,1),round(y,1)] for x,y in xy],'elev':[round(float(v),1) for v in es],'elevStep':30.0}
json.dump(out,open('tracks_final.json','w'))
