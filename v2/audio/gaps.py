# breath/gasp level between words: gaps.py file=LineId ...
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
from mlx_audio.stt.utils import load_model
L={l['id']:l for l in json.load(open('audio/lines.json'))}
m=load_model("mlx-community/Qwen3-ForcedAligner-0.6B-8bit")
for a in sys.argv[1:]:
    p,id=a.split('='); x,sr=sf.read(p)
    al=m.generate(p,text=L[id]['zh'],language='Chinese'); w=[(i.text,i.start_time,i.end_time) for i in getattr(al,'items',al)]
    ref=np.sqrt((x[np.abs(x)>.02]**2).mean()); n=int(.02*sr)
    hp=sosfilt(butter(4,1500,'highpass',fs=sr,output='sos'),x); o=[]
    for (t0,s0,e0),(t1,s1,e1) in zip(w,w[1:]):
        if s1-e0>=.16:
            q=x[int((e0+.05)*sr):int((s1-.05)*sr)]
            if len(q)>n:
                r=max(np.sqrt((q[i:i+n]**2).mean()) for i in range(0,len(q)-n+1,n//2)); o.append(f"{t0}|{t1}@{e0:.2f}+{s1-e0:.2f}:{20*np.log10(r/ref+1e-6):.0f}dB")
    print(p.split('/')[-1][:-4],f"speech {w[0][1]:.2f}-{w[-1][2]:.2f} = {w[-1][2]-w[0][1]:.2f}s",' '.join(o),flush=True)
