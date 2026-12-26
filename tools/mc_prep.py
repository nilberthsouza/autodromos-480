import json,math,time,urllib.request
P=json.load(open('mc_poly.json'))
S=(43.7350269,7.4212652)
lat0=sum(p['lat'] for p in P)/len(P);lon0=sum(p['lon'] for p in P)/len(P)
ky=111194.9;kx=111320*math.cos(math.radians(lat0))
xy=[((p['lon']-lon0)*kx,(p['lat']-lat0)*ky) for p in P]
# gira para começar na largada, sentido: norte primeiro
sx,sy=(S[1]-lon0)*kx,(S[0]-lat0)*ky
i0=min(range(len(xy)),key=lambda i:(xy[i][0]-sx)**2+(xy[i][1]-sy)**2)
xy=xy[i0:]+xy[:i0]
if xy[min(6,len(xy)-1)][1]<xy[0][1]:xy=[xy[0]]+xy[:0:-1]
# fecha folga e reamostra a cada 4 m
pts=xy+[xy[0]]
cum=[0]
for a,b in zip(pts,pts[1:]):cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
L=cum[-1];n=round(L/4);out=[];j=0
for k in range(n):
    d=k*L/n
    while cum[j+1]<d:j+=1
    f=(d-cum[j])/(cum[j+1]-cum[j]);out.append((pts[j][0]+(pts[j+1][0]-pts[j][0])*f,pts[j][1]+(pts[j+1][1]-pts[j][1])*f))
xy=out;print('len',round(L),'pts',len(xy))
cum=[0]
for a,b in zip(xy,xy[1:]+xy[:1]):cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
L=cum[-1]
# elevação a cada 30 m
ns=int(L//30);st=L/ns;loc=[]
j=0
for s in range(ns):
    d=s*st
    while cum[j+1]<d:j+=1
    f=(d-cum[j])/(cum[j+1]-cum[j]);x=xy[j][0]+(xy[(j+1)%len(xy)][0]-xy[j][0])*f;y=xy[j][1]+(xy[(j+1)%len(xy)][1]-xy[j][1])*f
    loc.append((lat0+y/ky,lon0+x/kx))
el=[]
for i in range(0,len(loc),100):
    q='|'.join(f'{a:.6f},{b:.6f}' for a,b in loc[i:i+100])
    for t in range(5):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.opentopodata.org/v1/srtm30m?locations='+q,headers={'User-Agent':'racing-game-prototype/1.0'}),timeout=60))
            el+=[x['elevation'] if x['elevation'] is not None else el[-1] for x in r['results']];break
        except Exception as e:print('retry',e);time.sleep(3)
    time.sleep(1.2)
# suaviza (periódico) e relativo à largada
w=3;ext=el[-w:]+el+el[:w];sm=[sum(ext[i+k] for k in range(2*w+1))/(2*w+1) for i in range(len(el))]
e0=sm[0];sm=[round(v-e0,1) for v in sm]
print('elev',min(sm),max(sm))
marks_ll=[('Sainte Dévote',43.7370,7.4217),('Beau Rivage',43.7374,7.4240),('Massenet',43.7379,7.4264),('Casino',43.7388,7.4275),('Mirabeau',43.7398,7.4283),('Grand Hotel (Fairmont)',43.7406,7.4294),('Portier',43.7410,7.4303),('Túnel',43.7395,7.4301),('Nouvelle Chicane',43.7371,7.4255),('Tabac',43.7368,7.4218),('Piscine',43.7352,7.4221),('La Rascasse',43.7325,7.4234),('Anthony Noghes',43.7324,7.4225)]
marks=[]
for nme,a,b in marks_ll:
    x,y=(b-lon0)*kx,(a-lat0)*ky
    i=min(range(len(xy)),key=lambda i:(xy[i][0]-x)**2+(xy[i][1]-y)**2)
    dd=math.hypot(xy[i][0]-x,xy[i][1]-y);marks.append((round(cum[i]),nme,round(dd)))
marks.sort();print(marks)
T=json.load(open('tracks_final.json'))
T['monaco']={'lat0':lat0,'lon0':lon0,'kx':kx,'ky':ky,'width':9.5,'len':round(L),'xy':[[round(x,1),round(y,1)] for x,y in xy],'elev':sm,'elevStep':st}
json.dump(T,open('tracks_final.json','w'))
json.dump([[m[0],m[1]] for m in marks],open('mc_marks.json','w'),ensure_ascii=False)
