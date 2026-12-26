import json,math
def key(p):return (round(p['lat'],6),round(p['lon'],6))
def chain(ways,tol=1e-5):
    ways=[w[:] for w in ways];cur=ways.pop(0)
    def close(a,b):return abs(a['lat']-b['lat'])<tol and abs(a['lon']-b['lon'])<tol
    changed=True
    while ways and changed:
        changed=False
        for w in ways:
            if close(cur[-1],w[0]):cur+=w[1:]
            elif close(cur[-1],w[-1]):cur+=w[::-1][1:]
            elif close(cur[0],w[-1]):cur=w[:-1]+cur
            elif close(cur[0],w[0]):cur=w[::-1][:-1]+cur
            else:continue
            ways.remove(w);changed=True;break
    return cur,ways
d=json.load(open('lm.json'))
mem=[m for m in d['elements'][0]['members'] if m['type']=='way' and m.get('role','')!='pit_lane' and m.get('geometry')]
ways=[m['geometry'] for m in mem]
c,rest=chain(ways)
print('lemans pts',len(c),'leftover ways',len(rest))
R=6371000
def length(P):
    return sum(math.hypot((b['lon']-a['lon'])*math.radians(1)*R*math.cos(math.radians(a['lat'])),(b['lat']-a['lat'])*math.radians(1)*R) for a,b in zip(P,P[1:]))
print('len m',length(c),'closed gap',math.hypot((c[0]['lon']-c[-1]['lon'])*73000,(c[0]['lat']-c[-1]['lat'])*111000))
json.dump(c,open('lemans_poly.json','w'))
sf=[m for m in d['elements'][0]['members'] if m['type']=='node']
print(sf)
