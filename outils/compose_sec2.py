# Section 02 : Amandine lève le bras vers le planning, la case du mercredi se retourne (bureau -> maison).
# Boucle : le bras monte et descend lentement, la case passe du bureau à la maison et revient.
import json, base64
D='sec2'; FPS=25; OP=72
import math
it=json.load(open(f'{D}/meta.json'))['items']
OUT='../site/assets/lottie'

def ease(t,v,h=False):
    k={"t":t,"s":v if isinstance(v,list) else [v]}
    if h: k["h"]=1
    else: k.update({"i":{"x":[0.4],"y":[1]},"o":{"x":[0.6],"y":[0]}})
    return k

PIV=(45,45); TIP=(416,114)   # épaule et bout du doigt, dans le PNG du bras
CIBLE=(1135,350)              # point visé sur la case du mercredi
b=it['amandine_bras']; vx,vy=TIP[0]-PIV[0],TIP[1]-PIV[1]; L=math.hypot(vx,vy)
a=math.degrees(math.asin((CIBLE[1]-b['y']-PIV[1])/L))
POINTE=round(a-math.degrees(math.atan2(vy,vx)),2); BAS=45
DX=CIBLE[0]-b['x']-PIV[0]-L*math.cos(math.radians(a))   # Amandine avancée vers le planning
for i in ('amandine','amandine_bras'): it[i]['x']+=DX
M=10
x0=min(m['x'] for m in it.values())-M; y0=min(m['y'] for m in it.values())-M
x1=max(m['x']+m['w'] for m in it.values())+M; y1=max(m['y']+m['h'] for m in it.values())+M
W,H=round(x1-x0),round(y1-y0)


def nerveux(t,v):   # départ vif, arrivée franche
    return {"t":t,"s":v if isinstance(v,list) else [v],"i":{"x":[0.2],"y":[1]},"o":{"x":[0.3],"y":[0]}}

def anim(i,cx,cy):
    if i in ('amandine','amandine_bras'):   # elle se penche un peu vers le planning en montrant
        p=lambda dx:[cx+dx,cy,0]
        k={"p":[nerveux(0,p(0)),nerveux(4,p(0)),nerveux(22,p(8)),nerveux(46,p(8)),nerveux(64,p(0))]}
        if i=='amandine_bras':   # monte, reste, descend : sans rebond
            k["r"]=[nerveux(0,BAS),nerveux(4,BAS),nerveux(22,POINTE),nerveux(46,POINTE),nerveux(64,BAS),nerveux(OP,BAS)]
        return k
    plein,plat,gros=[100,100,100],[0,100,100],[112,112,100]
    if i=='case_bureau':
        return {"s":[nerveux(0,plein),nerveux(18,plein),nerveux(22,plat),nerveux(50,plat),nerveux(55,gros),nerveux(60,plein)],
                "o":[ease(0,100,True),ease(22,0,True),ease(50,100,True)]}
    if i=='case_maison':
        return {"s":[nerveux(0,plat),nerveux(22,plat),nerveux(27,gros),nerveux(32,plein),nerveux(46,plein),nerveux(50,plat)],
                "o":[ease(0,0,True),ease(22,100,True),ease(50,0,True)]}
    if i in ('effet_1','effet_2'):   # pulsation douce, en décalage
        d=0 if i=='effet_1' else 18; o,sc=[],[]
        for t in range(-36,OP+36,18):
            v=((t-d)//18)%2==0
            if -18<=t<=OP+18:
                o.append(ease(t,100 if v else 25)); sc.append(ease(t,[108,108,100] if v else [92,92,100]))
        return {"o":o,"s":sc}
    return {}

ordre=['planning','case_maison','case_bureau','amandine','amandine_bras','effet_1','effet_2']  # du fond vers l'avant
assets,layers=[],[]
for i in ordre:
    m=it[i]
    assets.append({"id":i,"w":m['pw'],"h":m['ph'],"u":"","p":"data:image/png;base64,"+base64.b64encode(open(f'{D}/{i}.png','rb').read()).decode(),"e":1})
    ax,ay=PIV if i=='amandine_bras' else (m['pw']/2,m['ph']/2)
    ks={"o":{"a":0,"k":100},"r":{"a":0,"k":0},"p":{"a":0,"k":[m['x']-x0+ax,m['y']-y0+ay,0]},
        "a":{"a":0,"k":[ax,ay,0]},"s":{"a":0,"k":[100,100,100]}}
    for k,kf in anim(i,m['x']-x0+ax,m['y']-y0+ay).items(): ks[k]={"a":1,"k":kf}
    layers.insert(0,{"ddd":0,"ind":len(ordre)-ordre.index(i),"ty":2,"nm":i,"refId":i,"sr":1,"ks":ks,"ao":0,"ip":0,"op":OP,"st":0,"bm":0})
json.dump({"v":"5.7.4","fr":FPS,"ip":0,"op":OP,"w":W,"h":H,"nm":"sec2","ddd":0,"assets":assets,"layers":layers,"markers":[]},
          open(f'{OUT}/sec2.json','w'),separators=(',',':'))
print(W,H)
