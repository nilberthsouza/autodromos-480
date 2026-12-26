import json,math
D=json.load(open('tracks_final.json'))
def ways(fn):
    return json.load(open(fn))['elements']
SRC={'interlagos':('osm_sp.json',[('S do Senna','S do Senna'),('Curva do Sol','Curva do Sol'),('Reta Oposta','Reta Oposta'),('Descida do Lago','Descida do Lago'),('Ferradura','Ferradura'),('Curva do Laranjinha','Laranjinha'),('Pinherinho','Pinheirinho'),('Bico de Pato','Bico de Pato'),('Mergulho','Mergulho'),('Junção','Junção'),('Subida dos Boxes','Subida dos Boxes')]),
 'spa':('osm_spa.json',[('La Source','La Source'),('Eau Rouge','Eau Rouge'),('Raidillon','Raidillon'),('Kemmel','Reta Kemmel'),('Les Combes','Les Combes'),('Malmedy','Malmedy'),('Bruxelles','Bruxelles'),('Double Gauche','Pouhon'),('Campus','Campus'),('Fagnes','Fagnes'),('Courbe Paul Frère','Paul Frère'),('Blanchimont','Blanchimont'),('Chicane','Bus Stop')]),
 'lemans':('lm_tags.json',[('Courbe Dunlop','Courbe Dunlop'),('Chicane Dunlop','Chicane Dunlop'),('Esses de la Forêt','Esses'),('Tertre Rouge','Tertre Rouge'),('Chicane Daytona','Chicane Daytona'),('Chicane Michelin','Chicane Michelin'),('Virage de Mulsanne','Mulsanne'),("Virage d'Indianapolis",'Indianápolis'),("Virage d'Arnage",'Arnage'),('Virage Porsche','Curvas Porsche'),('Chicane Ford','Chicanes Ford')]),
 'nurb_gp':('osm_nr.json',[('Ford-Kurve','Ford-Kurve'),('Goodyear-Kehre','Goodyear-Kehre'),('Michael-Schumacher-S','Schumacher-S'),('NGK-Schikane','NGK-Schikane')]),
 'monaco':('osm_mc.json',[]),
 'nordschleife':('osm_nord.json',[('Hatzenbach','Hatzenbach'),('Hocheichen','Hocheichen'),('Quiddelbacher Höhe','Quiddelbacher Höhe'),('Flugplatz','Flugplatz'),('Schwedenkreuz','Schwedenkreuz'),('Aremberg','Aremberg'),('Fuchsröhre','Fuchsröhre'),('Adenauer Forst','Adenauer Forst'),('Hohenrain','Hohenrain'),('Galgenkopf','Galgenkopf'),('Döttinger Höhe','Döttinger Höhe'),('Antoniusbuche','Antoniusbuche'),('Tiergarten','Tiergarten'),('Mini-Karussell','Kleines Karussell')])}
out={}
for k,v in D.items():
    xy=v['xy'];kx,ky,lat0,lon0=v['kx'],v['ky'],v['lat0'],v['lon0']
    cum=[0]
    for a,b in zip(xy,xy[1:]+xy[:1]):cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    marks=[]
    fn,names=SRC[k];E=ways(fn)
    for osmn,disp in names:
        for e in E:
            if e.get('tags',{}).get('name')!=osmn:continue
            g=e['geometry'][len(e['geometry'])//2]
            x=(g['lon']-lon0)*kx;y=(g['lat']-lat0)*ky
            i=min(range(len(xy)),key=lambda i:(xy[i][0]-x)**2+(xy[i][1]-y)**2)
            dd=math.hypot(xy[i][0]-x,xy[i][1]-y)
            if dd<35:marks.append((round(cum[i]),disp))
            break
    marks.sort();ded=[]
    for m in marks:
        if not ded or m[0]-ded[-1][0]>60:ded.append(m)
    if k=='monaco':ded=[(192,'Sainte Dévote'),(420,'Beau Rivage'),(656,'Massenet'),(884,'Casino'),(1120,'Mirabeau Haute'),(1252,'Grand Hotel'),(1332,'Mirabeau Bas'),(1420,'Portier'),(1700,'Túnel'),(2108,'Nouvelle Chicane'),(2368,'Tabac'),(2556,'Piscine'),(2904,'La Rascasse'),(2996,'Anthony Noghes')]
    print(k,len(xy),round(cum[-1]),ded)
    flat=[]
    for x,y in xy:flat+= [x,y]
    out[k]={'xy':flat,'elev':v['elev'],'step':v['elevStep'],'len':round(cum[-1]),'marks':ded}
js='const TDATA='+json.dumps(out,separators=(',',':'),ensure_ascii=False)+';\n'
open('tracks_data.js','w',encoding='utf8').write(js);print(len(js))
