import sys,glob,json,re,numpy as np,soundfile as sf,os
from scipy.signal import resample_poly
from mlx_audio.stt.utils import load_model
m=load_model("mlx-community/Qwen3-ASR-1.7B-8bit")
L={l['id']:l for l in json.load(open('audio/lines.json'))}
def f0(x,sr):
    x=resample_poly(x,1,3); sr=sr//3; out=[]
    for i in range(0,len(x)-400,160):
        w=x[i:i+400]*np.hanning(400)
        if np.sqrt((w**2).mean())<.01: continue
        a=np.correlate(w,w,'full')[399:]; lo,hi=sr//420,sr//75; k=lo+a[lo:hi].argmax()
        if a[k]>.4*a[0]: out.append(sr/k)
    return np.array(out) if out else np.array([0.])
res={}
for p in sorted(sum([glob.glob(g) for g in sys.argv[1:]],[])):
    x,sr=sf.read(p); id=os.path.basename(p)[:3]
    t=m.generate(p,language="Chinese").text
    e=np.abs(x); n=int(.02*sr); r=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); on=np.where(r>.012)[0]
    f=f0(x,sr); chars=len(re.sub(r'\W','',L[id]['zh']))
    act=(on[-1]-on[0]+1)*.02
    norm=lambda s:re.sub(r'\W','',s).lower()
    print(p.split('takes/')[1],f"dur {len(x)/sr:.2f} act {act:.2f} cps {chars/act:.1f} f0 {np.median(f):.0f}±{f.std():.0f} peak {e.max():.2f}", 'OK ' if norm(t)==norm(L[id]['zh']) else 'DIFF', t,flush=True)
