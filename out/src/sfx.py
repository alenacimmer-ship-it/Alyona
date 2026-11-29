import numpy as np, wave, sys
SR=48000; D=24.5; out=np.zeros(int(SR*D)); rng=np.random.default_rng(7)
vol=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def lp(x,k):  # simple one-pole lowpass k in (0,1)
    y=np.zeros_like(x); s=0
    for i,v in enumerate(x): s+=k*(v-s); y[i]=s
    return y
def pop():
    n=int(.12*SR); t=np.arange(n)/SR; f=900*np.exp(-t*28)+260
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.03)*.75
def click():
    n=int(.03*SR); t=np.arange(n)/SR
    x=rng.standard_normal(n)*np.exp(-t/.004)*.25+np.sin(2*np.pi*2400*t)*np.exp(-t/.006)*.2
    return x
def noise_sweep(dur,peak,k0,k1,g):
    n=int(dur*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); y=np.zeros(n); s=0;s2=0
    ks=np.linspace(k0,k1,n)
    for i in range(n): s+=ks[i]*(x[i]-s); s2+=ks[i]*(s-s2); y[i]=s-s2*0.6
    e=np.where(t<peak,(t/peak)**2,np.exp(-(t-peak)/(dur*0.18)))
    y=y/np.abs(y).max(); return y*e*g
def add(sig,t):
    i=int(t*SR); j=min(len(out),i+len(sig)); out[i:j]+=sig[:j-i]
for t in [1.3,4.0,5.3,8.5,11.0,12.4,13.8,16.2,17.3,18.4,20.8]: add(pop(),t)
for t in [0,3.2,6.8,10.2,15.4,19.6]: add(click(),t+0.05)
for t in [3.2,6.8,10.2,15.4,19.6]: add(noise_sweep(.42,.22,.04,.35,.45),t-.22)
for t in [7.25,7.6]: add(noise_sweep(.26,.2,.12,.5,.35),t)
out*=vol; out=np.clip(out,-1,1)
st=np.stack([out,out],1); w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype('<i2').tobytes()); w.close(); print('peak',np.abs(out).max())
