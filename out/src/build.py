import numpy as np, wave, json
SR=48000
def load(f):
    w=wave.open(f); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
    a=np.interp(np.arange(int(len(a)*SR/sr))*sr/SR,np.arange(len(a)),a)
    idx=np.where(np.abs(a)>0.02)[0]; a=a[max(0,idx[0]-int(.03*SR)):idx[-1]+int(.06*SR)]; return a
S=json.load(open('segs.json'))
segs=[]; t=0; scenes=[]
LEAD,GAP,TAIL=0.3,0.2,0.4
for i,sc in enumerate(S):
    st=t; t+=LEAD; starts=[]
    for j in range(len(sc)):
        a=load(f'vo/{i}_{j}.wav'); starts.append(round(t,3)); segs.append((t,a)); t+=len(a)/SR+GAP
    t+=TAIL-GAP
    if i==5: t+=1.6
    scenes.append((st,t,starts)); t=round(t*30)/30  # cuts on frame boundaries
    scenes[-1]=(scenes[-1][0],t,starts)
D=t; voice=np.zeros(int(SR*D)+SR)
for s,a in segs: i=int(s*SR); voice[i:i+len(a)]+=a
voice=voice[:int(SR*D)]; voice*=0.89/np.abs(voice).max()
# config for the page
sc=scenes
cfg={'scenes':[[f's{i+1}',a,b] for i,(a,b,_) in enumerate(sc)],'dur':D,
 'plaques':{'s1':[sc[0][2][1]],'s2':[sc[1][2][0]+0.15,sc[1][2][1]],'s3':[sc[2][2][1]],
            's4':[sc[3][2][1],sc[3][2][2],sc[3][2][3]],'s5':sc[4][2],'s6':[sc[5][2][1]]}}
cfg['cross']=[sc[2][2][0]+0.45,sc[2][2][0]+0.8]
cfg['nick']=round(sc[5][2][1]+1.0,3)
json.dump(cfg,open('work/cfg.json','w'),ensure_ascii=False,indent=1); print(json.dumps(cfg,ensure_ascii=False))
# SFX
rng=np.random.default_rng(7); fx=np.zeros_like(voice)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def pop():
    n=int(.12*SR); tt=np.arange(n)/SR; f=900*np.exp(-tt*28)+260
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.03)*.75
def click():
    n=int(.03*SR); tt=np.arange(n)/SR
    return rng.standard_normal(n)*np.exp(-tt/.004)*.25+np.sin(2*np.pi*2400*tt)*np.exp(-tt/.006)*.2
def sweep(dur,peak,k0,k1,g):
    n=int(dur*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n); y=np.zeros(n); s=s2=0; ks=np.linspace(k0,k1,n)
    for i in range(n): s+=ks[i]*(x[i]-s); s2+=ks[i]*(s-s2); y[i]=s-s2*.6
    e=np.where(tt<peak,(tt/peak)**2,np.exp(-(tt-peak)/(dur*.18))); return y/np.abs(y).max()*e*g
def add(sig,t0):
    i=max(0,int(t0*SR)); j=min(len(fx),i+len(sig)); fx[i:j]+=sig[:j-i]
for k,v in cfg['plaques'].items():
    for t0 in v: add(pop(),t0)
for _,a,_ in cfg['scenes']: add(click(),a+.05)
for _,a,_ in cfg['scenes'][1:]: add(sweep(.42,.22,.04,.35,.45),a-.22)
for t0 in cfg['cross']: add(sweep(.26,.2,.12,.5,.35),t0)
mix=np.clip(voice+fx*0.6,-1,1)
st=np.stack([mix,mix],1); w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype('<i2').tobytes()); w.close(); print('dur',D,'frames',round(D*30))
