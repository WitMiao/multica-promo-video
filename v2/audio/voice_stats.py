# per-take delivery stats: median F0 (semitones re 200 Hz), F0 p90, start/end halves, centroid, pace, and loudest sound inside pauses (breaths)
import sys,json,glob,numpy as np,soundfile as sf,librosa
def stats(x,sr):
    x=x/ (np.sqrt((x[np.abs(x)>.02]**2).mean())+1e-9)*.1
    f0,v,_=librosa.pyin(x,fmin=110,fmax=520,sr=sr,frame_length=2048,hop_length=480)
    st=12*np.log2(f0/200); g=st[~np.isnan(st)]
    r=librosa.feature.rms(y=x,frame_length=960,hop_length=480)[0]; db=20*np.log10(r+1e-6); n=min(len(db),len(v)); db=db[:n]; v=v[:n]
    c=librosa.feature.spectral_centroid(y=x,sr=sr,n_fft=1024,hop_length=480)[0][:n]
    # breath: unvoiced run >=120 ms, level -50..-24 dB, away from the ends
    best=(0,-99,0); i=0
    q=db< -26
    while i<n:
        if q[i]:
            j=i
            while j<n and q[j]: j+=1
            if (j-i)*480/sr>=.12 and i>5 and j<n-5: 
                m=db[i+2:j-2].max() if j-i>5 else -99
                if m>best[1]: best=(i*480/sr,m,(j-i)*480/sr)
            i=j
        else: i+=1
    t=np.arange(len(st))*480/sr; k=t<t[-1]/2
    return dict(f0=np.median(g),p90=np.percentile(g,90),h1=np.nanmedian(st[k]),h2=np.nanmedian(st[~k]),cen=np.mean(c[db>-30]),sp=len(x)/sr,br=best)
if __name__=='__main__':
    for p in sys.argv[1:]:
        x,sr=sf.read(p); s=stats(x,sr); b=s['br']
        print(f"{p.split('/')[-1][:-4]:8s} f0 {s['f0']:5.1f} p90 {s['p90']:5.1f} halves {s['h1']:5.1f}/{s['h2']:5.1f} cen {s['cen']:5.0f} len {s['sp']:4.2f} pause@{b[0]:.2f}+{b[2]:.2f} {b[1]:.0f}dB")
