import json,os,re,soundfile as sf,sys,tempfile
from scipy.signal import resample_poly
from mlx_audio.stt.utils import load_model
x,sr=sf.read(sys.argv[1]); x=resample_poly(x.mean(1),1,3); T=json.load(open('src/timeline.json'))['vo'];A=json.load(open('audio/align.json'));L={l['id']:l['zh'] for l in json.load(open('audio/lines.json'))}
seg=os.path.join(tempfile.mkdtemp(),'seg.wav'); m=load_model("mlx-community/Qwen3-ASR-1.7B-8bit")
for id,t in T.items():
    sf.write(seg,x[int((t-.15)*16000):int((t+A[id]['dur']+.15)*16000)],16000); print(id,m.generate(seg,language='Chinese').text,flush=True)
