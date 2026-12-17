import json, base64, os
D='sec1'; FPS=25; OP=50
it=json.load(open(f'{D}/meta.json'))['items']
OUT='../site/assets/lottie'; IMG='../site/assets/img'
os.makedirs(OUT,exist_ok=True)
import shutil
for f in ('route','ligne','tableau'): shutil.copy(f'{D}/{f}.png',f'{IMG}/{f}.png')

def lin(t,v): return {"t":t,"s":v if isinstance(v,list) else [v],"i":{"x":[1],"y":[1]},"o":{"x":[0],"y":[0]}}
def ease(t,v): return {"t":t,"s":v if isinstance(v,list) else [v],"i":{"x":[0.5],"y":[1]},"o":{"x":[0.5],"y":[0]}}
def hold(t,v): return {"t":t,"s":v if isinstance(v,list) else [v],"h":1}

def build(name, parts):
    """parts: (id, x, y, scale, anim) in scene coords (top-left)"""
    box=[(x,y,x+it[i]['w']*s,y+it[i]['h']*s) for i,x,y,s,_ in parts]
    M=12; x0=min(b[0] for b in box)-M; y0=min(b[1] for b in box)-M; x1=max(b[2] for b in box)+M; y1=max(b[3] for b in box)+M
    W,H=round(x1-x0),round(y1-y0); assets=[]; layers=[]
    for n,(i,x,y,s,an) in enumerate(parts):
        m=it[i]; b64=base64.b64encode(open(f'{D}/{i}.png','rb').read()).decode()
        if i not in [a['id'] for a in assets]:
            assets.append({"id":i,"w":m['pw'],"h":m['ph'],"u":"","p":"data:image/png;base64,"+b64,"e":1})
        cx,cy=x-x0+m['w']*s/2, y-y0+m['h']*s/2; sc=m['w']/m['pw']*100*s
        ks={"o":{"a":0,"k":100},"r":{"a":0,"k":0},"p":{"a":0,"k":[cx,cy,0]},"a":{"a":0,"k":[m['pw']/2,m['ph']/2,0]},"s":{"a":0,"k":[sc,sc,100]}}
        for k,kf in an(cx,cy).items(): ks[k]={"a":1,"k":kf}
        layers.append({"ddd":0,"ind":n+1,"ty":2,"nm":i,"refId":i,"sr":1,"ks":ks,"ao":0,"ip":0,"op":OP,"st":0,"bm":0})
    json.dump({"v":"5.7.4","fr":FPS,"ip":0,"op":OP,"w":W,"h":H,"nm":name,"ddd":0,"assets":assets,"layers":layers,"markers":[]},
              open(f'{OUT}/{name}.json','w'),separators=(',',':'))
    return [round(x0,1),round(y0,1),W,H]

none=lambda cx,cy:{}
def wheel(cx,cy): return {"r":[lin(0,0),lin(OP,720)]}
def bounce(amp,per,ph=0):
    def f(cx,cy):
        k=[];t=0
        while t<=OP:
            k.append(ease(t,[cx,cy,0]))
            if t+per/2<=OP: k.append(ease(t+per/2,[cx,cy-amp,0]))
            t+=per
        return {"p":k}
    return f
def smoke(phase):
    def f(cx,cy):
        k=[];on=phase==0
        for t in range(0,OP,5): k.append(hold(t,100 if on else 0)); on=not on
        return {"o":k}
    return f
def speed(phase):
    def f(cx,cy):
        p,o=[],[]
        for c in range(-1,5):
            t0=c*12.5+phase;t1=t0+10
            if t1<0 or t0>OP: continue
            p.append(lin(max(0,t0),[cx-max(0,-t0)*6,cy,0])); o.append(lin(max(0,t0),100-max(0,-t0)*10))
            if t1<=OP: p.append(hold(t1,[cx-60,cy,0])); o.append(hold(t1,0))
        return {"p":p,"o":o}
    return f

def car(v, left, ground, s=1.0, ph=0):
    c=it[v]; wa,wv=it[v+'_roue_ar'],it[v+'_roue_av']
    gb=max(wa['y']+wa['h'],wv['y']+wv['h'])          # bas des roues dans le dessin
    dx,dy=left-c['x']*s, ground-gb*s
    P=lambda i:(it[i]['x']*s+dx, it[i]['y']*s+dy)
    cx,cy=P(v); w,h=c['w']*s,c['h']*s
    parts=[(v,cx,cy,s,bounce(3,12.5))]
    for r in ('ar','av'): parts.append((f'{v}_roue_{r}',*P(f'{v}_roue_{r}'),s,wheel))
    # fumée accrochée au pot d'échappement : coin bas-droit à l'arrière de la voiture
    fs=0.85*s; ex,ey=cx+0.03*w, cy+h*0.88
    for sfx,phs in (('a',0),('b',1)):
        f=it[f'{v}_fumee_{sfx}']; parts.insert(0,(f'{v}_fumee_{sfx}', ex-f['w']*fs, ey-f['h']*fs, fs, smoke(phs)))
    return build(v,parts)

G1, G2, G3 = 380, 700, 1046          # sol voie du fond, voie de devant, rails du tram
scene={}
scene['voiture2']=car('voiture2', 250, G1)          # bleue
scene['voiture3']=car('voiture3', 1180, G1)         # jaune
scene['voiture1']=car('voiture1', 380, G2)          # verte
t=it['tramway']; tx,ty=820, G3-t['h']+6
tp=[('tramway',tx,ty,1,bounce(2,10))]
for i,ph,yy in ((1,0,ty+90),(2,4,ty+145),(3,8,ty+200)):
    m=it[f'tram_vitesse_{i}']; tp.append((f'tram_vitesse_{i}', tx-m['w']-40-(i%2)*30, yy, 1, speed(ph)))
scene['tram']=build('tram',tp)
L=it['ligne']; R=it['route']; T=it['tableau']; ts=0.72
scene['ligne1']=[45, G1-4, 1830, L['h']]
scene['ligne2']=[45, G2-4, 1830, L['h']]
scene['route']=[45, G3-4, 1830, R['h']]
scene['tableau']=[1560, G2-T['h']*ts+6, round(T['w']*ts), round(T['h']*ts)]
json.dump(scene,open('scene_sec1.json','w'))
print(json.dumps(scene))
