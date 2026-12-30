# copy chosen takes, trim silence, align characters
import json,numpy as np,soundfile as sf,os
P={"L01":"serena/L01_2","L02":"serena/L02_1","L03":"serena/L03_1","L04":"serena/L04_3","L05":"serena/L05_1","L06":"calm/L06_02","L07":"serena/L07_2","L08":"calm/L08_15","L09":"calm/L09_11","L10":"serena/L10_0","L11":"serena/L11_3","L12":"serena/L12_3","L13":"serena/L13_3","L14":"serena/L14_3","L15":"brand/L15_02","L16":"serena/L16_1","L17":"brand/L17_01"}
from mlx_audio.stt.utils import load_model
from scipy.signal import butter,sosfiltfilt
def soften_breaths(x,sr,cut=-16):
    """Turn down isolated breaths: unvoiced sound >=80 ms with silence on both sides."""
    n=int(.01*sr); fr=lambda y:np.array([np.sqrt((y[i:i+n]**2).mean())+1e-9 for i in range(0,len(y)-n,n)])
    ref=np.sqrt((x[np.abs(x)>.02]**2).mean()); r=20*np.log10(fr(x)/ref)
    lo=20*np.log10(fr(sosfiltfilt(butter(4,[90,500],'bandpass',fs=sr,output='sos'),x))/ref)
    on=r>-30; g=np.ones(len(x)); i=0; hit=[]
    while i<len(on):
        if not on[i]: i+=1; continue
        j=i
        while j<len(on) and on[j]: j+=1
        if 8<=j-i<=45 and i>3 and j<len(on)-3 and lo[i:j].max()<-24 and r[i:j].max()<-6:
            a,b=max(0,(i-1)*n),(j+1)*n; f=int(.02*sr); G=10**(cut/20); g[a:b]=G; g[a-f:a]=np.linspace(1,G,f); g[b:b+f]=np.linspace(G,1,f); hit.append((round(i*.01,2),round((j-i)*.01,2),round(float(r[i:j].max()))))
        i=j
    return x*g,hit
L={l['id']:l for l in json.load(open('audio/lines.json'))}
m=load_model("mlx-community/Qwen3-ForcedAligner-0.6B-8bit"); out={}
os.makedirs('audio/vo',exist_ok=True)
for id,p in P.items():
    x,sr=sf.read(f'audio/takes/{p}.wav'); n=int(.01*sr)
    r=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); on=np.where(r>.008)[0]
    a=max(0,on[0]*n-int(.03*sr)); b=min(len(x),on[-1]*n+int(.12*sr)); y=x[a:b].copy()
    y,br=soften_breaths(y,sr); print(id,'breaths',br)
    f=int(.008*sr); y[:f]*=np.linspace(0,1,f); g=int(.06*sr); y[-g:]*=np.linspace(1,0,g)
    sf.write(f'audio/vo/{id}.wav',y,sr)
    al=m.generate(f'audio/vo/{id}.wav',text=L[id]['zh'],language='Chinese')
    it=getattr(al,'items',al); w=[(i.text,round(i.start_time,2),round(i.end_time,2)) for i in it]
    out[id]=dict(dur=round(len(y)/sr,3),words=w); print(id,out[id]['dur'],' '.join(f'{t}@{s}' for t,s,e in w))
json.dump(out,open('audio/align.json','w'),ensure_ascii=False,indent=0)
